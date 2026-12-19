"""Cut a short voice clip for each step with ffmpeg."""

import re
import subprocess
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

PADDING_S = 0.3
SHORTEST_S, LONGEST_S = 2.0, 8.0


def _ffmpeg(*args: str) -> str:
    """Run ffmpeg and return its log."""
    done = subprocess.run([get_ffmpeg_exe(), "-nostdin", *args], capture_output=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise RuntimeError(f"ffmpeg failed: {done.stderr[-500:]}")
    return done.stderr


def recording_length(recording: Path) -> float:
    """Length of the sound in seconds. It plays the file through, because some files don't state their length."""
    log = _ffmpeg("-i", str(recording), "-vn", "-f", "null", "-")
    times = re.findall(r"time=(\d+):(\d+):([\d.]+)", log)
    if not times:
        raise RuntimeError("ffmpeg found no sound in that file")
    hours, minutes, seconds = times[-1]
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def clip_window(start_s: float, end_s: float, recording_s: float) -> tuple[float, float]:
    """Where to cut: a little air around the words, 2 to 8 seconds in all, inside the recording."""
    start = max(0.0, start_s - PADDING_S)
    length = min(max(end_s + PADDING_S - start, SHORTEST_S), LONGEST_S)
    end = min(start + length, recording_s)
    return max(0.0, min(start, end - SHORTEST_S)), end


def cut_clip(recording: Path, start_s: float, end_s: float, clip: Path) -> None:
    _ffmpeg("-y", "-ss", f"{start_s:.2f}", "-to", f"{end_s:.2f}", "-i", str(recording), "-vn", "-ac", "1", "-b:a", "64k", str(clip))
