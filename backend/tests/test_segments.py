from backend.segments import build_segments


def word(text, start_s, end_s):
    return {
        "type": "pronunciation",
        "start_time": str(start_s),
        "end_time": str(end_s),
        "alternatives": [{"content": text}],
    }


def mark(text):
    return {"type": "punctuation", "alternatives": [{"content": text}]}


def lines(*items):
    return [str(segment) for segment in build_segments({"results": {"items": list(items)}})]


def test_splits_after_a_sentence_ends():
    assert lines(
        word("Ghee", 0.5, 0.9), word("daalo", 1.0, 1.4), mark("."), word("Ab", 1.5, 1.7), word("chalao", 1.8, 2.3)
    ) == ["[0.5–1.4] Ghee daalo.", "[1.5–2.3] Ab chalao"]


def test_splits_after_a_hindi_full_stop():
    assert lines(word("घी", 0.0, 0.4), word("डालो", 0.5, 0.9), mark("।"), word("अब", 1.0, 1.2)) == [
        "[0.0–0.9] घी डालो।",
        "[1.0–1.2] अब",
    ]


def test_splits_on_a_long_pause_but_not_a_short_one():
    assert lines(word("thoda", 0.0, 0.5), word("sa", 1.7, 2.0), word("namak", 3.3, 3.8)) == [
        "[0.0–2.0] thoda sa",
        "[3.3–3.8] namak",
    ]


def test_comma_does_not_split():
    assert lines(word("namak", 0.0, 0.5), mark(","), word("mirch", 0.6, 1.0)) == ["[0.0–1.0] namak, mirch"]


def test_silent_recording_has_no_segments():
    assert lines() == []


def test_a_short_leftover_rejoins_the_line_before_it():
    talk = [word(f"w{i}", i * 0.5, i * 0.5 + 0.4) for i in range(14)]
    leftover = [word("aur", 7.0, 7.3), word("daalo", 7.4, 7.8), mark(".")]
    assert lines(*talk, *leftover) == [
        "[0.0–7.8] " + " ".join(f"w{i}" for i in range(14)) + " aur daalo.",
    ]


def test_a_long_unbroken_stretch_splits_so_each_line_fits_a_voice_clip():
    # A cook who talks for 10 s without a full stop or a pause: one word every half second.
    talk = [word(f"w{i}", i * 0.5, i * 0.5 + 0.4) for i in range(20)]
    assert lines(*talk) == [
        "[0.0–6.9] " + " ".join(f"w{i}" for i in range(14)),
        "[7.0–9.9] " + " ".join(f"w{i}" for i in range(14, 20)),
    ]
