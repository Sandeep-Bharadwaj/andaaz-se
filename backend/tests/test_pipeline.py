import json
import sys
import wave
from pathlib import Path

import pytest

from backend.agent import WrittenRecipe
from backend.pipeline import RecordingProblem, keep_transcript, main, reuse_transcript

TRANSCRIPT = {
    "results": {
        "items": [
            {
                "type": "pronunciation",
                "start_time": "0.5",
                "end_time": "1.2",
                "alternatives": [{"content": "Ghee"}],
            },
            {
                "type": "pronunciation",
                "start_time": "1.3",
                "end_time": "2.6",
                "alternatives": [{"content": "daalo"}],
            },
            {"type": "punctuation", "alternatives": [{"content": "."}]},
        ],
        "language_codes": [{"language_code": "hi-IN", "duration_in_seconds": 2.0}],
    }
}

RECIPE = WrittenRecipe(
    title="Ghee",
    servings="2 to 3 people (assumed)",
    ingredients=[{"name": "ghee", "spoken_quantity": None, "estimate": "about 1 tbsp (assumed)", "vague": False, "assumed": True}],
    steps=[
        {
            "n": 1,
            "instruction": "Add the ghee.",
            "original_words": "ghee daalo",
            "cue": None,
            "time_hint": None,
            "heat": None,
            "vague_notes": [],
            "start_s": 0.5,
            "end_s": 2.6,
        }
    ],
    questions_for_cook=[],
)


def write_silence(path, seconds=3.0, rate=8000):
    with wave.open(str(path), "w") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"\x00\x00" * int(rate * seconds))


def fake_write_recipe(segments, model=None):
    return RECIPE


def refuse_aws(*args, **kwargs):
    raise AssertionError("this path must not call AWS")


def test_keep_transcript_never_overwrites_the_raw_file(tmp_path):
    source = tmp_path / "saved.json"
    source.write_text('{"raw": true}', encoding="utf-8")
    folder = tmp_path / "job"
    folder.mkdir()
    kept = folder / "transcript.json"
    kept.write_text('{"already": "here"}', encoding="utf-8")

    keep_transcript(source, folder)

    assert kept.read_text(encoding="utf-8") == '{"already": "here"}'
    assert source.read_text(encoding="utf-8") == '{"raw": true}'


def test_reuse_writes_recipe_and_clips_without_transcribe(tmp_path, monkeypatch):
    recording = tmp_path / "clip.wav"
    write_silence(recording)
    source = tmp_path / "saved" / "transcript.json"
    source.parent.mkdir()
    raw = json.dumps(TRANSCRIPT)
    source.write_text(raw, encoding="utf-8")
    folder = tmp_path / "out"
    folder.mkdir()

    monkeypatch.setattr("backend.pipeline.write_recipe", fake_write_recipe)
    monkeypatch.setattr("backend.pipeline.transcribe_recording", refuse_aws)
    monkeypatch.setattr("backend.pipeline.upload_recording", refuse_aws)
    monkeypatch.setattr("backend.pipeline.boto3.client", refuse_aws)
    monkeypatch.setattr("backend.pipeline.synthesize", lambda text, language: b"ID3spoken")

    recipe = reuse_transcript(recording, source, ["hi-IN"], folder, lambda stage: None)

    assert recipe.title == "Ghee"
    assert recipe.language_mix == {"hi-IN": 1.0}
    assert source.read_text(encoding="utf-8") == raw
    assert (folder / "recipe.json").is_file()
    assert (folder / "step-1.mp3").stat().st_size > 0
    assert (folder / "spoken-1.mp3").read_bytes() == b"ID3spoken"
    assert (folder / "transcript.json").read_text(encoding="utf-8") == raw
    assert (folder / "transcript.txt").read_text(encoding="utf-8") == "[0.5–2.6] Ghee daalo."
    assert (folder / "transcript-raw.txt").read_text(encoding="utf-8") == "Ghee daalo."


def test_cli_from_transcript_skips_transcribe_and_keeps_the_source(tmp_path, monkeypatch):
    recording = tmp_path / "clip.wav"
    write_silence(recording)
    source_folder = tmp_path / "job"
    source_folder.mkdir()
    source = source_folder / "transcript.json"
    raw = json.dumps(TRANSCRIPT)
    source.write_text(raw, encoding="utf-8")

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "backend.pipeline",
            "--from-transcript",
            str(source),
            "--recording",
            str(recording),
            "--output",
            str(source_folder),
        ],
    )
    monkeypatch.setattr("backend.pipeline.write_recipe", fake_write_recipe)
    monkeypatch.setattr("backend.pipeline.transcribe_recording", refuse_aws)
    monkeypatch.setattr("backend.pipeline.upload_recording", refuse_aws)
    monkeypatch.setattr("backend.pipeline.boto3.client", refuse_aws)
    monkeypatch.setattr("backend.pipeline.synthesize", lambda text, language: b"ID3spoken")
    monkeypatch.setattr("backend.pipeline.config.S3_BUCKET", None)

    main()

    assert source.read_text(encoding="utf-8") == raw
    recipe = json.loads((source_folder / "recipe.json").read_text(encoding="utf-8"))
    assert recipe["title"] == "Ghee"
    assert (source_folder / "step-1.mp3").stat().st_size > 0


def test_reuse_rejects_a_silent_transcript(tmp_path, monkeypatch):
    recording = tmp_path / "clip.wav"
    write_silence(recording)
    source = tmp_path / "transcript.json"
    source.write_text(json.dumps({"results": {"items": []}}), encoding="utf-8")
    folder = tmp_path / "out"
    folder.mkdir()
    monkeypatch.setattr("backend.pipeline.write_recipe", fake_write_recipe)
    monkeypatch.setattr("backend.pipeline.boto3.client", refuse_aws)

    with pytest.raises(RecordingProblem, match="couldn't hear anyone speaking"):
        reuse_transcript(recording, source, ["hi-IN"], folder, lambda stage: None)
    assert source.read_text(encoding="utf-8") == json.dumps({"results": {"items": []}})


def test_a_recording_local_stt_cannot_read_gets_a_message_for_the_cook(tmp_path, monkeypatch):
    from botocore.exceptions import ClientError

    from backend import pipeline
    from backend.local_stt import TranscriptionFailed

    class NoTranscriptYet:
        def download_file(self, *args):
            raise ClientError({"Error": {"Code": "404"}}, "HeadObject")

    def transcribe_fails(*args, **kwargs):
        raise TranscriptionFailed("invalid data found when processing input")

    monkeypatch.setattr(pipeline, "recording_seconds", lambda recording: 60.0)
    monkeypatch.setattr(pipeline.boto3, "client", lambda *args, **kwargs: NoTranscriptYet())
    monkeypatch.setattr(pipeline, "transcribe_recording", transcribe_fails)
    with pytest.raises(pipeline.RecordingProblem, match="couldn't read the speech"):
        pipeline.make_recipe("20261219-084600-abcdef", tmp_path / "a.mp3", "uploads/x/source.mp3", ["hi-IN"], tmp_path, lambda stage: None)


def test_make_recipe_transcribes_locally_and_uploads_the_transcript(tmp_path, monkeypatch):
    from botocore.exceptions import ClientError

    from backend import pipeline
    from backend.transcribe import transcript_key

    uploaded = {}

    class FakeS3:
        def download_file(self, *args):
            raise ClientError({"Error": {"Code": "404"}}, "HeadObject")

        def upload_file(self, path, bucket, key, ExtraArgs=None):
            uploaded[key] = Path(path).read_text(encoding="utf-8")

    monkeypatch.setattr(pipeline, "recording_seconds", lambda recording: 60.0)
    monkeypatch.setattr(pipeline.boto3, "client", lambda *args, **kwargs: FakeS3())
    monkeypatch.setattr(pipeline.config, "S3_BUCKET", "bucket")
    monkeypatch.setattr(pipeline, "transcribe_recording", lambda *args, **kwargs: TRANSCRIPT)
    monkeypatch.setattr(pipeline, "finish_recipe", lambda *args, **kwargs: RECIPE)

    recipe = pipeline.make_recipe(
        "20261219-084600-abcdef", tmp_path / "a.mp3", "uploads/x/source.mp3", ["hi-IN"], tmp_path, lambda stage: None
    )

    assert recipe.title == "Ghee"
    saved = json.loads((tmp_path / "transcript.json").read_text(encoding="utf-8"))
    assert saved == TRANSCRIPT
    assert json.loads(uploaded[transcript_key("20261219-084600-abcdef")]) == TRANSCRIPT


def test_a_recording_stopped_at_the_limit_is_not_refused_for_a_fraction_over_it(tmp_path, monkeypatch):
    from backend import pipeline

    monkeypatch.setattr(pipeline, "MAX_MINUTES", 8)
    monkeypatch.setattr(pipeline, "recording_length", lambda recording: 8 * 60 + 0.7)
    assert pipeline.recording_seconds(tmp_path / "a.webm") == 480.7
    monkeypatch.setattr(pipeline, "recording_length", lambda recording: 8 * 60 + pipeline.LENGTH_SLACK_S + 1)
    with pytest.raises(pipeline.RecordingProblem, match="over 8 minutes"):
        pipeline.recording_seconds(tmp_path / "a.webm")
