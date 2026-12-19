"""Transcribe a recording on this machine with faster-whisper.

The recipe pipeline still expects Amazon Transcribe's JSON: timed word items,
a full transcript string, and language times. This module writes that shape so
segments, clips, and the recipe page keep working.
"""

from __future__ import annotations

import logging
import os
import subprocess
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

from backend import config
from backend.languages import check_languages

# Split these off a Whisper word so build_segments can still break on sentence ends.
PUNCTUATION = {".", ",", "?", "!", ";", ":", "।", "۔", "…"}

WHISPER_LANGUAGE = {
    "hi-IN": "hi",
    "en-IN": "en",
    "ta-IN": "ta",
    "te-IN": "te",
    "kn-IN": "kn",
    "ml-IN": "ml",
    "mr-IN": "mr",
    "bn-IN": "bn",
    "gu-IN": "gu",
    "pa-IN": "pa",
    "ne-NP": "ne",
}

TRANSCRIBE_LANGUAGE = {whisper: code for code, whisper in WHISPER_LANGUAGE.items()}
TRANSCRIBE_LANGUAGE["or"] = "or-IN"

_model = None
_model_device = None


class TranscriptionFailed(RuntimeError):
    """The local speech-to-text engine could not read the recording."""


def transcript_text_key(job_id: str) -> str:
    return f"transcripts/{job_id}.txt"


def whisper_language(languages: list[str]) -> str | None:
    """One chosen language is passed to Whisper. A mix is left for Whisper to detect."""
    languages = check_languages(languages)
    if len(languages) == 1:
        return WHISPER_LANGUAGE.get(languages[0])
    return None


def transcribe_language_code(whisper_code: str | None, languages: list[str]) -> str:
    if whisper_code and whisper_code in TRANSCRIBE_LANGUAGE:
        return TRANSCRIBE_LANGUAGE[whisper_code]
    return languages[0]


def split_token(text: str) -> list[tuple[str, str]]:
    """Turn 'daalo.' into a word and a punctuation mark, like Amazon Transcribe items."""
    token = (text or "").strip()
    if not token:
        return []
    trailing = []
    while token and token[-1] in PUNCTUATION:
        trailing.append(token[-1])
        token = token[:-1]
    parts = []
    if token:
        parts.append(("pronunciation", token))
    for mark in reversed(trailing):
        parts.append(("punctuation", mark))
    if not parts:
        parts.append(("punctuation", text.strip()))
    return parts


def items_from_words(words: list[dict], language_code: str) -> list[dict]:
    """Build Transcribe-style items from Whisper words with start, end, and text."""
    items = []
    for word in words:
        start_s = float(word["start"])
        end_s = float(word["end"])
        confidence = word.get("probability")
        for kind, content in split_token(str(word.get("word", ""))):
            item = {
                "id": len(items),
                "type": kind,
                "alternatives": [
                    {
                        "confidence": "0.0" if kind == "punctuation" or confidence is None else f"{float(confidence):.3f}",
                        "content": content,
                    }
                ],
                "language_code": language_code,
            }
            if kind == "pronunciation":
                item["start_time"] = f"{start_s:.3f}"
                item["end_time"] = f"{end_s:.3f}"
            items.append(item)
    return items


def items_from_segments(segments: list[dict], language_code: str) -> list[dict]:
    """If word times are missing, keep one timed item per spoken line."""
    words = []
    for segment in segments:
        text = str(segment.get("text", "")).strip()
        if not text:
            continue
        words.append(
            {
                "start": float(segment["start"]),
                "end": float(segment["end"]),
                "word": text,
                "probability": None,
            }
        )
    return items_from_words(words, language_code)


def raw_transcript_text(transcript: dict) -> str:
    """The untimed words saved with the transcript JSON."""
    texts = [
        str(entry.get("transcript", "")).strip()
        for entry in transcript.get("results", {}).get("transcripts", [])
    ]
    joined = " ".join(text for text in texts if text).strip()
    if joined:
        return joined
    words = []
    for item in transcript.get("results", {}).get("items", []):
        content = item.get("alternatives", [{}])[0].get("content", "")
        if item.get("type") == "punctuation":
            if words:
                words[-1] += content
            elif content:
                words.append(content)
        elif content:
            words.append(content)
    return " ".join(words).strip()


def transcript_from_whisper(
    *,
    job_name: str,
    language_code: str,
    duration_s: float,
    words: list[dict] | None = None,
    segments: list[dict] | None = None,
    text: str = "",
) -> dict:
    """Pack local STT output into the JSON the rest of the pipeline already reads."""
    if words:
        items = items_from_words(words, language_code)
    else:
        items = items_from_segments(segments or [], language_code)
    spoken = text.strip() or raw_transcript_text({"results": {"items": items, "transcripts": []}})
    speech_s = 0.0
    timed = [item for item in items if item["type"] == "pronunciation"]
    if timed:
        speech_s = max(0.0, float(timed[-1]["end_time"]) - float(timed[0]["start_time"]))
    if not speech_s:
        speech_s = max(0.0, float(duration_s or 0.0))
    return {
        "jobName": job_name,
        "status": "COMPLETED",
        "engine": "faster-whisper",
        "results": {
            "transcripts": [{"transcript": spoken}],
            "language_codes": [{"language_code": language_code, "duration_in_seconds": round(speech_s, 2)}],
            "items": items,
        },
    }


def _cuda_runtime_ready() -> bool:
    """A GPU driver is not enough: CTranslate2 also needs the CUDA math libraries."""
    try:
        import ctypes

        import ctranslate2

        if ctranslate2.get_cuda_device_count() <= 0:
            return False
        if os.name == "nt":
            ctypes.WinDLL("cublas64_12.dll")
        else:
            ctypes.CDLL("libcublas.so.12")
        return True
    except Exception:
        return False


def _device_and_compute() -> tuple[str, str]:
    device = (os.getenv("WHISPER_DEVICE") or "").strip().lower()
    compute = (os.getenv("WHISPER_COMPUTE_TYPE") or "").strip()
    if device in {"cpu", "cuda"}:
        if not compute:
            compute = "float16" if device == "cuda" else "int8"
        return device, compute
    if _cuda_runtime_ready():
        return "cuda", compute or "float16"
    return "cpu", compute or "int8"


def _load_model(device: str | None = None, compute: str | None = None):
    """Load the Whisper model once. CUDA is tried first, then the CPU."""
    global _model, _model_device
    if _model is not None and device is None:
        return _model
    from faster_whisper import WhisperModel

    if device is None or compute is None:
        device, compute = _device_and_compute()
    try:
        _model = WhisperModel(config.WHISPER_MODEL, device=device, compute_type=compute)
        _model_device = device
        logging.info("Loaded faster-whisper %s on %s (%s)", config.WHISPER_MODEL, device, compute)
        return _model
    except Exception:
        if device != "cuda":
            raise
        logging.exception("CUDA Whisper failed to load; falling back to the CPU")
        _model = WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8")
        _model_device = "cpu"
        return _model


def load_audio(recording: Path):
    """Decode any pipeline recording to 16 kHz mono float32 with the project's ffmpeg."""
    import numpy as np

    done = subprocess.run(
        [
            get_ffmpeg_exe(),
            "-nostdin",
            "-i",
            str(recording),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "f32le",
            "pipe:1",
        ],
        capture_output=True,
    )
    if done.returncode:
        detail = done.stderr.decode("utf-8", errors="replace")[-300:]
        raise TranscriptionFailed(detail or "ffmpeg could not read that recording")
    audio = np.frombuffer(done.stdout, dtype=np.float32)
    if audio.size == 0:
        raise TranscriptionFailed("ffmpeg found no sound in that recording")
    return audio


def _transcribe_audio(audio, language: str | None):
    """Run Whisper, and retry on the CPU if CUDA libraries are missing at inference time."""
    model = _load_model()
    try:
        segments_iter, info = model.transcribe(
            audio,
            language=language,
            word_timestamps=True,
            vad_filter=True,
        )
        return list(segments_iter), info
    except Exception:
        if _model_device != "cuda":
            raise
        logging.exception("CUDA Whisper failed during transcription; falling back to the CPU")
        model = _load_model(device="cpu", compute="int8")
        segments_iter, info = model.transcribe(
            audio,
            language=language,
            word_timestamps=True,
            vad_filter=True,
        )
        return list(segments_iter), info


def transcribe_recording(recording: Path, languages: list[str], job_name: str = "local") -> dict:
    """Write down a recording with faster-whisper and return Transcribe-compatible JSON."""
    languages = check_languages(languages)
    language = whisper_language(languages)
    try:
        audio = load_audio(recording)
        whisper_segments, info = _transcribe_audio(audio, language)
    except TranscriptionFailed:
        raise
    except Exception as error:
        raise TranscriptionFailed(str(error) or "faster-whisper could not read that recording") from error

    words = []
    lines = []
    texts = []
    for segment in whisper_segments:
        line = (segment.text or "").strip()
        if line:
            texts.append(line)
        lines.append({"start": float(segment.start), "end": float(segment.end), "text": segment.text or ""})
        for word in segment.words or []:
            words.append(
                {
                    "start": float(word.start),
                    "end": float(word.end),
                    "word": word.word,
                    "probability": getattr(word, "probability", None),
                }
            )

    detected = getattr(info, "language", None)
    language_code = transcribe_language_code(detected if language is None else language, languages)
    duration_s = float(getattr(info, "duration", 0.0) or 0.0)
    transcript = transcript_from_whisper(
        job_name=job_name,
        language_code=language_code,
        duration_s=duration_s,
        words=words or None,
        segments=lines,
        text=" ".join(texts),
    )
    return transcript
