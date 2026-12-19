import json
import subprocess
from pathlib import Path

from imageio_ffmpeg import get_ffmpeg_exe

from backend.agent import Recipe, Step
from backend.visual import VisualCue, add_visual_cues, chosen_steps, frame_times, has_video


def write_video(path: Path, seconds: float = 6) -> None:
    subprocess.run(
        [
            get_ffmpeg_exe(),
            "-nostdin",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"testsrc=size=640x360:rate=10:duration={seconds}",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=440:duration={seconds}",
            "-shortest",
            "-pix_fmt",
            "yuv420p",
            str(path),
        ],
        check=True,
        capture_output=True,
    )


def sample_recipe() -> Recipe:
    return Recipe(
        title="Test pan",
        servings="2 to 3 people (assumed)",
        ingredients=[{"name": "ghee", "spoken_quantity": None, "estimate": "about 1 tbsp (assumed)", "vague": False, "assumed": True}],
        steps=[
            {
                "n": 1,
                "instruction": "Heat the pan.",
                "original_words": "pan garam karo",
                "cue": None,
                "time_hint": None,
                "heat": None,
                "vague_notes": [],
                "start_s": 0.4,
                "end_s": 2.6,
            },
            {
                "n": 2,
                "instruction": "Add the ghee.",
                "original_words": "ghee daalo",
                "cue": None,
                "time_hint": None,
                "heat": None,
                "vague_notes": [],
                "start_s": 2.8,
                "end_s": 5.2,
            },
        ],
        questions_for_cook=[],
        language_mix={"hi-IN": 1.0},
    )


def test_audio_only_files_are_not_treated_as_video(tmp_path):
    audio = tmp_path / "clip.wav"
    audio.write_bytes(b"not a real wav")
    assert has_video(audio) is False


def test_frame_times_stay_inside_the_step():
    assert frame_times(10, 14) == [11.0, 12.0, 13.0]
    assert frame_times(10, 14, 2) == [11.32, 12.68]


def test_a_long_recipe_looks_across_the_video_not_only_the_start():
    steps = [
        Step(
            n=n,
            instruction=f"Step {n}",
            original_words="karo",
            cue=None,
            time_hint=None,
            heat=None,
            vague_notes=[],
            start_s=float(n),
            end_s=float(n) + 3,
        )
        for n in range(1, 40)
    ]
    looked = chosen_steps(steps)
    assert looked[0].n == 1
    assert looked[-1].n == 39
    assert len(looked) * 2 <= 30
    assert any(step.n > 20 for step in looked)


def test_visual_loop_gives_every_step_a_cue_or_null(tmp_path):
    video = tmp_path / "clip.mp4"
    write_video(video)
    recipe = sample_recipe()

    def fake_ask(frames, step):
        if step.n == 2:
            raise RuntimeError("vision failed")
        middle = frames[1][0]
        return VisualCue(visual_cue="The pan looks empty.", estimated_amount=None, is_estimate=False, frame_timestamp=middle)

    add_visual_cues(recipe, video, tmp_path, "job", upload=False, ask=fake_ask)

    for step in recipe.steps:
        cue = step.visual_cue
        assert cue is None or VisualCue.model_validate(cue)
    assert recipe.steps[0].visual_cue["visual_cue"] == "The pan looks empty."
    assert recipe.steps[1].visual_cue is None
    assert (tmp_path / "step-1.jpg").is_file()


def test_a_guessed_amount_must_be_marked_as_an_estimate():
    try:
        VisualCue(visual_cue="A spoon of salt.", estimated_amount="1 tsp", is_estimate=False, frame_timestamp=1.0)
    except Exception as error:
        assert "estimate" in str(error)
    else:
        raise AssertionError("an unmarked guess should be rejected")
