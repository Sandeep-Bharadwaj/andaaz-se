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


def frame_times(start_s: float, end_s: float) -> list[float]:
    span = end_s - start_s
    return [round(start_s + span * fraction, 2) for fraction in FRAME_FRACTIONS]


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


def ask_vision(frames: list[tuple[float, Path]], step: Step, client=None) -> VisualCue:
    """Ask the vision model about one step. Retries when Bedrock throttles."""
    client = client or boto3.client("bedrock-runtime", region_name=config.VISION_REGION)
    times = ", ".join(f"{at:.2f}s" for at, _ in frames)
    content = [
        {
            "text": (
                f"{PROMPT}\nStep {step.n}: {step.instruction}\n"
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

    chosen: list[Step] = []
    frames_used = 0
    for step in recipe.steps:
        if frames_used + len(FRAME_FRACTIONS) > MAX_FRAMES:
            break
        chosen.append(step)
        frames_used += len(FRAME_FRACTIONS)

    calls = 0
    call_lock = threading.Lock()
    s3 = boto3.client("s3", region_name=config.AWS_REGION) if upload and config.S3_BUCKET else None

    def one(step: Step) -> tuple[int, VisualCue | None, Path | None]:
        nonlocal calls
        frames = []
        for at in frame_times(step.start_s, step.end_s):
            dest = folder / f"step-{step.n}-{at:.2f}.jpg"
            grab_frame(video, at, dest)
            frames.append((at, dest))
        with call_lock:
            calls += 1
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

    logging.info("Visual cues: %s Bedrock calls, %s frames, %s steps looked at", calls, frames_used, len(chosen))
    return recipe
