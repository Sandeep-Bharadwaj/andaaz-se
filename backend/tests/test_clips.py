import wave

import pytest

from backend.clips import clip_window, cut_clip, recording_length


@pytest.mark.parametrize(
    ("step", "recording_s", "window"),
    [
        ((10.0, 14.0), 60.0, (9.7, 14.3)),  # 0.3 s of air on both sides
        ((0.1, 4.0), 60.0, (0.0, 4.3)),  # nothing before the recording starts
        ((56.0, 59.9), 60.0, (55.7, 60.0)),  # nothing after it ends
        ((10.0, 10.5), 60.0, (9.7, 11.7)),  # never under 2 s
        ((59.5, 59.9), 60.0, (58.0, 60.0)),  # not even at the end
        ((10.0, 40.0), 60.0, (9.7, 17.7)),  # never over 8 s
        ((0.2, 0.9), 1.5, (0.0, 1.5)),  # unless the whole recording is shorter
    ],
)
def test_clip_window(step, recording_s, window):
    assert clip_window(*step, recording_s) == pytest.approx(window)


def write_silence(path, seconds=3.0, rate=8000):
    with wave.open(str(path), "w") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"\x00\x00" * int(rate * seconds))


def test_recording_length_and_cut_clip(tmp_path):
    recording = tmp_path / "silence.wav"
    write_silence(recording)
    length = recording_length(recording)
    assert length == pytest.approx(3.0, abs=0.15)

    clip = tmp_path / "step.mp3"
    start, end = clip_window(0.5, 1.2, length)
    cut_clip(recording, start, end, clip)
    assert clip.stat().st_size > 0
    assert recording_length(clip) == pytest.approx(end - start, abs=0.2)


def test_recording_length_rejects_a_file_with_no_sound(tmp_path):
    notes = tmp_path / "notes.txt"
    notes.write_text("not a recording", encoding="utf-8")
    with pytest.raises(RuntimeError, match="ffmpeg failed"):
        recording_length(notes)
