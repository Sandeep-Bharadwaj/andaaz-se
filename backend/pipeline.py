"""Turn a recording into a recipe with voice clips: S3 -> speech-to-text -> recipe agent -> ffmpeg -> S3.

Local runs use faster-whisper. The live Vercel site uses Amazon Transcribe, because Whisper cannot fit in the function bundle.

    python -m backend.pipeline recording.m4a
    python -m backend.pipeline recording.m4a --languages kn-IN
    python -m backend.pipeline --from-transcript output/<job>/transcript.json --recording samples/.../clip.m4a
"""

import argparse
import json
import logging
import os
import secrets
import sys
import time
from collections.abc import Callable
from pathlib import Path

import boto3
from boto3.exceptions import Boto3Error
from botocore.exceptions import BotoCoreError, ClientError

from backend import config
from backend.agent import Recipe, write_recipe
from backend.clips import clip_window, cut_clip, recording_length
from backend.speak import synthesize, voice_language
from backend.visual import add_visual_cues
from backend.local_stt import (
    TranscriptionFailed,
    raw_transcript_text,
    transcript_text_key,
    transcribe_recording,
)
from backend.segments import build_segments
from backend.transcribe import (
    MEDIA_FORMATS,
    TranscribeFailed,
    language_mix,
    start_job,
    transcript_key,
    upload_recording,
    wait_for_job,
)

# Vercel stops a function after 5 minutes, and the whole job runs inside one, so the live site takes shorter recordings.
# A 6-minute recording took about 3 minutes 15 seconds from upload to recipe there.
MAX_MINUTES = 8 if os.getenv("VERCEL") else 20
LENGTH_SLACK_S = 5  # encoders and timers overshoot a little; a recording stopped at the limit must still pass


class RecordingProblem(Exception):
    """Something about the recording that the cook can fix. The page shows the message as it is."""


def new_job_id() -> str:
    return f"{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"


def recipe_key(job_id: str) -> str:
    return f"recipes/{job_id}.json"


def clip_key(job_id: str, step: int) -> str:
    return f"clips/{job_id}/step-{step}.mp3"


def spoken_key(job_id: str, step: int) -> str:
    return f"spoken/{job_id}/step-{step}.mp3"


def add_spoken_steps(recipe: Recipe, folder: Path, job_id: str, upload: bool = True, speak=None) -> None:
    """Speak each step instruction with Polly and keep the mp3 next to the cook's clip."""
    speak = speak or synthesize
    s3 = boto3.client("s3", region_name=config.AWS_REGION) if upload and config.S3_BUCKET else None
    for step in recipe.steps:
        text = (step.instruction or "").strip()
        if not text:
            continue
        try:
            language = voice_language(text) or "en-IN"
            audio = speak(text, language)
            path = folder / f"spoken-{step.n}.mp3"
            path.write_bytes(audio)
            if s3:
                s3.upload_file(
                    str(path),
                    config.S3_BUCKET,
                    spoken_key(job_id, step.n),
                    ExtraArgs={"ContentType": "audio/mpeg"},
                )
        except Exception:
            logging.exception("Spoken step %s failed for %s", step.n, job_id)


def recording_seconds(recording: Path) -> float:
    try:
        length_s = recording_length(recording)
    except RuntimeError as error:
        raise RecordingProblem("We couldn't find any sound in that file. Try another recording.") from error
    if length_s > MAX_MINUTES * 60 + LENGTH_SLACK_S:
        raise RecordingProblem(f"That recording is over {MAX_MINUTES} minutes long. Trim it and try again.")
    return length_s


def make_recipe(
    job_id: str, recording: Path, recording_key: str, languages: list[str], folder: Path, report: Callable[[str], None]
) -> Recipe:
    """Process a recording that is already in S3, and keep a copy of every result in `folder`.

    The recipe is saved last, so once it is in S3 the whole job is done.
    """
    s3 = boto3.client("s3", region_name=config.AWS_REGION)
    length_s = recording_seconds(recording)

    report("transcribing")
    transcript_path = folder / "transcript.json"
    try:
        s3.download_file(config.S3_BUCKET, transcript_key(job_id), str(transcript_path))
    except ClientError:
        if os.getenv("VERCEL"):
            transcribe_with_amazon(s3, job_id, recording_key, languages, transcript_path)
        else:
            transcribe_locally(s3, job_id, recording, languages, transcript_path)
    return finish_recipe(job_id, recording, languages, folder, report, length_s)


def transcribe_locally(s3, job_id: str, recording: Path, languages: list[str], transcript_path: Path) -> None:
    """Write the recording down with faster-whisper on this machine and keep the JSON in S3."""
    try:
        transcript = transcribe_recording(recording, languages, job_name=job_id)
    except TranscriptionFailed as failure:
        logging.warning("Local transcription for %s failed: %s", job_id, failure)
        raise RecordingProblem(
            "We couldn't read the speech in that recording. Try another file, or save it again as an mp3 or m4a."
        ) from failure
    transcript_path.write_text(json.dumps(transcript, ensure_ascii=False, indent=2), encoding="utf-8")
    s3.upload_file(
        str(transcript_path),
        config.S3_BUCKET,
        transcript_key(job_id),
        ExtraArgs={"ContentType": "application/json"},
    )


def transcribe_with_amazon(s3, job_id: str, recording_key: str, languages: list[str], transcript_path: Path) -> None:
    """Write the recording down with Amazon Transcribe. The live site has no Whisper bundle."""
    transcribe = boto3.client("transcribe", region_name=config.AWS_REGION)
    try:
        start_job(transcribe, config.S3_BUCKET, job_id, recording_key, languages)
    except ClientError as error:
        if error.response.get("Error", {}).get("Code") != "ConflictException":
            raise
    try:
        wait_for_job(transcribe, job_id)
    except TranscribeFailed as failure:
        logging.warning("Transcribe job %s failed: %s", job_id, failure)
        raise RecordingProblem(
            "Amazon Transcribe couldn't read that recording. Try another file, or save it again as an mp3 or m4a."
        ) from failure
    s3.download_file(config.S3_BUCKET, transcript_key(job_id), str(transcript_path))


def finish_recipe(
    job_id: str,
    recording: Path,
    languages: list[str],
    folder: Path,
    report: Callable[[str], None],
    length_s: float | None = None,
    transcript_path: Path | None = None,
    upload: bool = True,
) -> Recipe:
    """Write the recipe and clips from a saved transcript. Does not transcribe the recording again."""
    if length_s is None:
        length_s = recording_seconds(recording)

    source = transcript_path or (folder / "transcript.json")
    transcript = json.loads(source.read_text(encoding="utf-8"))
    segments = build_segments(transcript)
    if not segments:
        raise RecordingProblem("We couldn't hear anyone speaking in that recording. Try another one.")

    # The recipe agent is fed these timed lines. The page shows the same text.
    save_input_transcript(folder, transcript, segments)

    report("writing")
    mix = language_mix(transcript) or {languages[0]: 1.0}
    recipe = Recipe(**write_recipe(segments).model_dump(), language_mix=mix)

    report("clipping")
    s3 = boto3.client("s3", region_name=config.AWS_REGION) if upload else None
    if s3:
        s3.upload_file(
            str(folder / "transcript.txt"),
            config.S3_BUCKET,
            transcript_text_key(job_id),
            ExtraArgs={"ContentType": "text/plain; charset=utf-8"},
        )
    for step in recipe.steps:
        clip = folder / f"step-{step.n}.mp3"
        cut_clip(recording, *clip_window(step.start_s, step.end_s, length_s), clip)
        if s3:
            s3.upload_file(str(clip), config.S3_BUCKET, clip_key(job_id, step.n), ExtraArgs={"ContentType": "audio/mpeg"})

    report("looking")
    try:
        add_visual_cues(recipe, recording, folder, job_id, upload=upload)
    except Exception:
        logging.exception("Visual cues failed for %s; saving the recipe without them", job_id)

    try:
        add_spoken_steps(recipe, folder, job_id, upload=upload)
    except Exception:
        logging.exception("Spoken steps failed for %s; saving the recipe without them", job_id)

    (folder / "recipe.json").write_text(recipe.model_dump_json(indent=2), encoding="utf-8")
    if s3:
        s3.upload_file(
            str(folder / "recipe.json"),
            config.S3_BUCKET,
            recipe_key(job_id),
            ExtraArgs={"ContentType": "application/json"},
        )
    return recipe


def input_transcript_text(segments) -> str:
    """The timed lines that write_recipe receives."""
    return "\n".join(str(segment) for segment in segments)


def save_input_transcript(folder: Path, transcript: dict, segments) -> None:
    """Keep the timed input text, and the raw words, next to transcript.json."""
    timed_path = folder / "transcript.txt"
    if not timed_path.exists():
        timed_path.write_text(input_transcript_text(segments), encoding="utf-8")
    raw_path = folder / "transcript-raw.txt"
    raw = raw_transcript_text(transcript)
    if raw and not raw_path.exists():
        raw_path.write_text(raw, encoding="utf-8")


def keep_transcript(source: Path, folder: Path) -> None:
    """Copy the raw transcript into `folder` unless one is already there. Never overwrite."""
    dest = folder / "transcript.json"
    if dest.exists() or dest.resolve() == source.resolve():
        return
    dest.write_bytes(source.read_bytes())


def reuse_transcript(
    recording: Path, transcript_path: Path, languages: list[str], folder: Path, report: Callable[[str], None]
) -> Recipe:
    """Rebuild the recipe and clips from a saved transcript. Does not transcribe or upload a job."""
    length_s = recording_seconds(recording)
    keep_transcript(transcript_path, folder)
    return finish_recipe(
        folder.name,
        recording,
        languages,
        folder,
        report,
        length_s,
        transcript_path=transcript_path,
        upload=False,
    )


def print_recipe(recipe: Recipe, folder: Path, extra: str = "") -> None:
    print(f"\n{recipe.title}")
    for step in recipe.steps:
        print(f"{step.n:2}. [{step.start_s:.1f}–{step.end_s:.1f}] {step.instruction}\n      “{step.original_words}”")
    print(f"\nTranscript, recipe and clips: {folder}{extra}")


def main() -> None:
    # Windows can't print Hindi to a pipe or file in its default encoding.
    sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Turn a cooking recording into a recipe with voice clips.")
    parser.add_argument("recording", nargs="?", type=Path, help="mp3, m4a, wav, mp4 or webm file")
    parser.add_argument(
        "--languages",
        default=config.TRANSCRIBE_LANGUAGES,
        help="comma-separated language codes (default: %(default)s)",
    )
    parser.add_argument("--from-transcript", type=Path, help="saved transcript JSON; skip speech-to-text and reuse this file")
    parser.add_argument("--recording", dest="recording_option", type=Path, help="recording to cut clips from")
    parser.add_argument("--output", type=Path, help="folder for the recipe and clips (default: a new folder under output/)")
    args = parser.parse_args()

    recording = args.recording_option or args.recording
    if args.recording_option and args.recording and args.recording_option.resolve() != args.recording.resolve():
        parser.error("pass the recording once, either as a file or with --recording")
    if recording is None:
        parser.error("a recording is required")
    if not recording.is_file():
        parser.error(f"file not found: {recording}")
    if recording.suffix.lower().lstrip(".") not in MEDIA_FORMATS:
        parser.error(f"unsupported format, use one of: {', '.join(sorted(MEDIA_FORMATS))}")

    started = time.monotonic()

    def report(stage: str) -> None:
        print(f"{time.monotonic() - started:4.0f} s  {stage}", flush=True)

    if args.from_transcript:
        if not args.from_transcript.is_file():
            parser.error(f"file not found: {args.from_transcript}")
        folder = args.output or (Path("output") / new_job_id())
        folder.mkdir(parents=True, exist_ok=True)
        try:
            recipe = reuse_transcript(recording, args.from_transcript, args.languages.split(","), folder, report)
        except (Boto3Error, BotoCoreError, ClientError, RecordingProblem, RuntimeError) as error:
            sys.exit(f"Stopped: {error}")
        report("done")
        print_recipe(recipe, folder)
        return

    if not config.S3_BUCKET:
        parser.error("S3_BUCKET is not set, see .env.example")

    job_id = new_job_id()
    folder = Path("output") / job_id
    folder.mkdir(parents=True)

    try:
        report("uploading")
        s3 = boto3.client("s3", region_name=config.AWS_REGION)
        recording_key = upload_recording(s3, config.S3_BUCKET, job_id, recording)
        recipe = make_recipe(job_id, recording, recording_key, args.languages.split(","), folder, report)
    except (Boto3Error, BotoCoreError, ClientError, RecordingProblem, RuntimeError) as error:
        sys.exit(f"Stopped: {error}")
    report("done")
    print_recipe(recipe, folder, f" and s3://{config.S3_BUCKET} (job {job_id})")


if __name__ == "__main__":
    main()
