from backend.local_stt import (
    items_from_words,
    raw_transcript_text,
    split_token,
    transcript_from_whisper,
    whisper_language,
)
from backend.segments import build_segments
from backend.transcribe import language_mix


def test_split_token_peels_sentence_punctuation():
    assert split_token(" daalo.") == [("pronunciation", "daalo"), ("punctuation", ".")]
    assert split_token("डालो।") == [("pronunciation", "डालो"), ("punctuation", "।")]
    assert split_token("ghee") == [("pronunciation", "ghee")]


def test_one_language_is_passed_to_whisper_and_a_mix_is_left_open():
    assert whisper_language(["kn-IN"]) == "kn"
    assert whisper_language(["hi-IN"]) == "hi"
    assert whisper_language(["en-IN", "hi-IN"]) is None


def test_whisper_words_become_timed_transcribe_items():
    items = items_from_words(
        [
            {"start": 0.5, "end": 1.2, "word": " Ghee", "probability": 0.9},
            {"start": 1.3, "end": 2.6, "word": " daalo.", "probability": 0.8},
        ],
        "hi-IN",
    )
    assert [item["type"] for item in items] == ["pronunciation", "pronunciation", "punctuation"]
    assert items[0]["start_time"] == "0.500"
    assert items[1]["alternatives"][0]["content"] == "daalo"
    assert items[2]["alternatives"][0]["content"] == "."
    assert "start_time" not in items[2]


def test_local_transcript_json_still_builds_timed_segments():
    transcript = transcript_from_whisper(
        job_name="job-1",
        language_code="hi-IN",
        duration_s=3.0,
        words=[
            {"start": 0.5, "end": 1.2, "word": "Ghee", "probability": 0.91},
            {"start": 1.3, "end": 2.6, "word": "daalo.", "probability": 0.88},
        ],
        text="Ghee daalo.",
    )
    assert transcript["engine"] == "faster-whisper"
    assert transcript["results"]["transcripts"] == [{"transcript": "Ghee daalo."}]
    assert language_mix(transcript) == {"hi-IN": 1.0}
    assert [str(segment) for segment in build_segments(transcript)] == ["[0.5–2.6] Ghee daalo."]
    assert raw_transcript_text(transcript) == "Ghee daalo."


def test_segment_times_are_kept_when_word_times_are_missing():
    transcript = transcript_from_whisper(
        job_name="job-1",
        language_code="en-IN",
        duration_s=4.0,
        segments=[{"start": 0.2, "end": 1.8, "text": "Add the ghee."}],
        text="Add the ghee.",
    )
    lines = [str(segment) for segment in build_segments(transcript)]
    assert lines == ["[0.2–1.8] Add the ghee."]
