import json
import sys
import wave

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
    monkeypatch.setattr("backend.pipeline.start_job", refuse_aws)
    monkeypatch.setattr("backend.pipeline.wait_for_job", refuse_aws)
    monkeypatch.setattr("backend.pipeline.upload_recording", refuse_aws)
    monkeypatch.setattr("backend.pipeline.boto3.client", refuse_aws)

    recipe = reuse_transcript(recording, source, ["hi-IN"], folder, lambda stage: None)

    assert recipe.title == "Ghee"
    assert recipe.language_mix == {"hi-IN": 1.0}
    assert source.read_text(encoding="utf-8") == raw
    assert (folder / "recipe.json").is_file()
    assert (folder / "step-1.mp3").stat().st_size > 0
    assert (folder / "transcript.json").read_text(encoding="utf-8") == raw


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
    monkeypatch.setattr("backend.pipeline.start_job", refuse_aws)
    monkeypatch.setattr("backend.pipeline.wait_for_job", refuse_aws)
    monkeypatch.setattr("backend.pipeline.upload_recording", refuse_aws)
    monkeypatch.setattr("backend.pipeline.boto3.client", refuse_aws)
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
