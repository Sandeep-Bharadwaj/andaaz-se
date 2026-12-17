"""Turn Amazon Transcribe word items into timed, sentence-length segments."""

from dataclasses import dataclass

SENTENCE_END = {".", "?", "!", "।"}  # "।" is the Hindi full stop
MAX_PAUSE_S = 1.2


@dataclass
class Segment:
    start_s: float
    end_s: float
    text: str

    def __str__(self) -> str:
        return f"[{self.start_s:.1f}–{self.end_s:.1f}] {self.text}"


def build_segments(transcript: dict) -> list[Segment]:
    """Start a new segment after a sentence ends or when the cook pauses."""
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
        if current and start_s - current.end_s <= MAX_PAUSE_S:
            current.text += f" {text}"
            current.end_s = end_s
        else:
            current = Segment(start_s, end_s, text)
            segments.append(current)

    return segments
