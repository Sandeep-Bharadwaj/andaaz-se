"""Look at a cooking video and add a visual cue to each recipe step.

Audio-only uploads skip this. A failed step is logged and left blank so the recipe can still save.
"""

import json
import logging
import re
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from imageio_ffmpeg import get_ffmpeg_exe
from pydantic import BaseModel, Field, model_validator

from backend import config
from backend.agent import Recipe, Step

AUDIO_ONLY = {".mp3", ".m4a", ".wav"}
FRAME_WIDTH = 768
FRAME_FRACTIONS = (0.25, 0.50, 0.75)
MAX_FRAMES = 30
WORKERS = 4
RETRIES = 3

PROMPT = """\
You are helping a first-time cook follow one step of a recipe.
The images are frames from that step of the cooking video. The step text is what the cook said.

Describe only what is visible and useful:
- the colour or texture of the food
- how much of an ingredient is being added, relative to the pan or a spoon
- the flame level, if it is visible
- the utensil being used

Use the food names from the dish and the step. Do not rename the food.
Do not copy an amount from the step text. Put an amount in estimated_amount only when the frames show it, such as a spoonful or how full the pan is.
Do not say the food is fried, boiled, raw, or coated unless the frames show that.
If the frames show nothing useful, return an empty result.
Never invent a quantity or a cue that is not visible.
If you estimate an amount from what you see, mark it as an estimate.

Return only JSON:
{"visual_cue": string or null, "estimated_amount": string or null, "is_estimate": boolean, "frame_timestamp": number}

frame_timestamp must be one of the frame times given below.
If the result is empty, set visual_cue and estimated_amount to null, is_estimate to false, and frame_timestamp to the middle frame time.
"""


class VisualCue(BaseModel):
    visual_cue: str | None = None
    estimated_amount: str | None = None
    is_estimate: bool = False
    frame_timestamp: float = Field(ge=0)

    @model_validator(mode="after")
    def estimates_are_marked(self):
        cue = (self.visual_cue or "").strip() or None
        amount = (self.estimated_amount or "").strip() or None
        self.visual_cue = cue
        self.estimated_amount = amount
        if amount and not self.is_estimate:
            raise ValueError("a guessed amount must be marked as an estimate")
        if self.is_estimate and not amount:
            raise ValueError("is_estimate needs an estimated amount")
        return self


def frame_key(job_id: str, step: int) -> str:
    return f"frames/{job_id}/step-{step}.jpg"


def has_video(recording: Path) -> bool:
    """True when the file has a picture stream. mp3, m4a and wav are audio only."""
    if recording.suffix.lower() in AUDIO_ONLY:
        return False
    done = subprocess.run(
        [get_ffmpeg_exe(), "-nostdin", "-i", str(recording)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return "Video:" in (done.stderr or "")


def frame_times(start_s: float, end_s: float, count: int = 3) -> list[float]:
    span = end_s - start_s
    fractions = (0.33, 0.67) if count == 2 else FRAME_FRACTIONS
    return [round(start_s + span * fraction, 2) for fraction in fractions]


def frames_per_step(step_count: int) -> int:
    """Use 3 frames when they fit under the cap, otherwise 2."""
    if step_count * len(FRAME_FRACTIONS) <= MAX_FRAMES:
        return len(FRAME_FRACTIONS)
    return 2


def chosen_steps(steps: list[Step]) -> list[Step]:
    """Keep every step when the frame cap allows it. Otherwise spread the looked-at steps across the recipe."""
    per_step = frames_per_step(len(steps))
    limit = max(1, MAX_FRAMES // per_step)
    if len(steps) <= limit:
        return list(steps)
    if limit == 1:
        return [steps[0]]
    indexes = []
    for slot in range(limit):
        index = round(slot * (len(steps) - 1) / (limit - 1))
        if index not in indexes:
            indexes.append(index)
    return [steps[index] for index in indexes]


def grab_frame(video: Path, at_s: float, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(
        [
            get_ffmpeg_exe(),
            "-nostdin",
            "-y",
            "-ss",
            f"{at_s:.2f}",
            "-i",
            str(video),
            "-frames:v",
            "1",
            "-vf",
            f"scale={FRAME_WIDTH}:-2",
            "-q:v",
            "4",
            str(dest),
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if done.returncode or not dest.is_file() or dest.stat().st_size == 0:
        raise RuntimeError(f"ffmpeg could not grab a frame at {at_s:.2f}s")


def _json_object(text: str) -> dict:
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("the vision model did not return JSON")
    return json.loads(match.group(0))


def _throttled(error: Exception) -> bool:
    if isinstance(error, ClientError):
        code = error.response.get("Error", {}).get("Code", "")
        return code in {"ThrottlingException", "TooManyRequestsException", "ServiceUnavailableException", "ModelTimeoutException"}
    return False


def ask_vision(frames: list[tuple[float, Path]], step: Step, client=None, title: str = "") -> VisualCue:
    """Ask the vision model about one step. Retries when Bedrock throttles."""
    client = client or boto3.client("bedrock-runtime", region_name=config.VISION_REGION)
    times = ", ".join(f"{at:.2f}s" for at, _ in frames)
    dish = f"Dish: {title}\n" if title else ""
    content = [
        {
            "text": (
                f"{PROMPT}\n{dish}Step {step.n}: {step.instruction}\n"
                f"Cook's words: {step.original_words}\n"
                f"Frame times: {times}"
            )
        }
    ]
    for _, path in frames:
        content.append({"image": {"format": "jpeg", "source": {"bytes": path.read_bytes()}}})

    last_error: Exception | None = None
    for attempt in range(RETRIES):
        try:
            response = client.converse(
                modelId=config.VISION_MODEL_ID,
                messages=[{"role": "user", "content": content}],
                inferenceConfig={"maxTokens": 1200},
            )
            text = "".join(block.get("text", "") for block in response["output"]["message"]["content"] if block.get("text"))
            try:
                cue = VisualCue.model_validate(_json_object(text))
            except (ValueError, json.JSONDecodeError):
                if attempt == RETRIES - 1:
                    raise
                logging.warning("Vision model returned no usable JSON for step %s; trying again", step.n)
                continue
            allowed = {at for at, _ in frames}
            if cue.frame_timestamp not in allowed:
                cue.frame_timestamp = frames[len(frames) // 2][0]
            return cue
        except (ClientError, BotoCoreError) as error:
            last_error = error
            if not _throttled(error) or attempt == RETRIES - 1:
                raise
            time.sleep(2**attempt)
    raise last_error or RuntimeError("the vision model gave no answer")


def _best_frame(frames: list[tuple[float, Path]], cue: VisualCue | None) -> Path:
    if cue is None:
        return frames[len(frames) // 2][1]
    return min(frames, key=lambda item: abs(item[0] - cue.frame_timestamp))[1]


def add_visual_cues(
    recipe: Recipe,
    video: Path,
    folder: Path,
    job_id: str,
    upload: bool = True,
    ask=ask_vision,
) -> Recipe:
    """Fill step.visual_cue from the video. Audio-only files are left unchanged."""
    if not has_video(video):
        logging.info("Visual cues skipped for %s: audio only", video.name)
        return recipe

    chosen = chosen_steps(recipe.steps)
    per_step = frames_per_step(len(recipe.steps))
    frames_used = len(chosen) * per_step

    calls = 0
    call_lock = threading.Lock()
    s3 = boto3.client("s3", region_name=config.AWS_REGION) if upload and config.S3_BUCKET else None

    def one(step: Step) -> tuple[int, VisualCue | None, Path | None]:
        nonlocal calls
        frames = []
        for at in frame_times(step.start_s, step.end_s, per_step):
            dest = folder / f"step-{step.n}-{at:.2f}.jpg"
            grab_frame(video, at, dest)
            frames.append((at, dest))
        with call_lock:
            calls += 1
        if ask is ask_vision:
            cue = ask_vision(frames, step, title=recipe.title)
        else:
            cue = ask(frames, step)
        return step.n, cue, _best_frame(frames, cue)

    results: dict[int, tuple[VisualCue | None, Path | None]] = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {pool.submit(one, step): step.n for step in chosen}
        for future in as_completed(futures):
            step_n = futures[future]
            try:
                _, cue, best = future.result()
                results[step_n] = (cue, best)
            except Exception:
                logging.exception("Visual cue failed for step %s", step_n)
                results[step_n] = (None, None)

    for step in recipe.steps:
        cue, best = results.get(step.n, (None, None))
        step.visual_cue = cue.model_dump() if cue else None
        if best and best.is_file():
            saved = folder / f"step-{step.n}.jpg"
            saved.write_bytes(best.read_bytes())
            if s3:
                s3.upload_file(
                    str(saved),
                    config.S3_BUCKET,
                    frame_key(job_id, step.n),
                    ExtraArgs={"ContentType": "image/jpeg"},
                )

    logging.info(
        "Visual cues: %s Bedrock calls, %s frames, %s of %s steps looked at",
        calls,
        frames_used,
        len(chosen),
        len(recipe.steps),
    )
    return recipe
