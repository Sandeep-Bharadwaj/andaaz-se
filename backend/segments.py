"""Turn Amazon Transcribe word items into timed, sentence-length segments."""

from dataclasses import dataclass

SENTENCE_END = {".", "?", "!", "।"}  # "।" is the Hindi full stop
MAX_PAUSE_S = 1.2
MAX_LENGTH_S = 7.0  # so that one segment fits in a voice clip


@dataclass
class Segment:
    start_s: float
    end_s: float
    text: str

    def __str__(self) -> str:
        return f"[{self.start_s:.1f}–{self.end_s:.1f}] {self.text}"


def build_segments(transcript: dict) -> list[Segment]:
    """Start a new segment when a sentence ends, the cook pauses, or the segment gets too long."""
    segments = []
    current = None

    for item in transcript["results"]["items"]:
        text = item["alternatives"][0]["content"]

        # Punctuation has no times of its own, so it joins the word before it.
        if item["type"] == "punctuation":
            if current:
                current.text += text
                if text in SENTENCE_END:
                    current = None
            continue

        start_s, end_s = float(item["start_time"]), float(item["end_time"])
        if current and start_s - current.end_s <= MAX_PAUSE_S and end_s - current.start_s <= MAX_LENGTH_S:
            current.text += f" {text}"
            current.end_s = end_s
        else:
            current = Segment(start_s, end_s, text)
            segments.append(current)

    return glue_short_lines(segments)


def glue_short_lines(segments: list[Segment]) -> list[Segment]:
    """Join a leftover fragment back onto the line before it when that still fits a voice clip."""
    glued: list[Segment] = []
    for segment in segments:
        if glued:
            previous = glued[-1]
            gap = segment.start_s - previous.end_s
            combined = segment.end_s - previous.start_s
            unfinished = previous.text[-1:] not in SENTENCE_END
            short = (segment.end_s - segment.start_s) < 1.0 or (previous.end_s - previous.start_s) < 1.0
            if gap <= MAX_PAUSE_S and combined <= 8.0 and unfinished and short:
                previous.text += f" {segment.text}"
                previous.end_s = segment.end_s
                continue
        glued.append(segment)
    return glued
