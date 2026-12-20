"""The web app: serves frontend/ and the three routes its page uses.

    uvicorn backend.app:app

POST /upload-url   {"filename": "halwa.m4a"}
                   -> {"job_id", "upload_url", "content_type"}: the page PUTs the file to upload_url (presigned S3)
POST /jobs         {"job_id", "languages": ["en-IN", "hi-IN"]}
                   -> {"job_id"}: starts processing the uploaded file
GET  /jobs/{id}    -> {"status": "transcribing" | "writing" | "clipping"}
                   -> {"status": "done", "recipe": Recipe, "clips": {"1": url, "2": url}, "recording": url, "transcript": "timed lines"}
                   -> {"status": "failed", "error": "a message the cook can act on"}
                   -> 404 if there is no such job
POST /jobs/{id}/ask {"question"}
                   -> {"answer", "step"}: a grounded answer about that recipe
POST /sample/ask    {"question"}
                   -> {"answer", "step"}: a grounded answer about the sample recipe
POST /speak         {"text"}
                   -> audio/mpeg: the answer spoken by Amazon Polly
POST /listen-url    {"language": "auto" | "kn-IN"}
                   -> {"url", "sample_rate"}: a signed Amazon Transcribe streaming link for one spoken question
POST /jobs/{id}/chat {"question" | "audio", "language", "history", "speak"}
POST /sample/chat   -> {"question", "heard", "answer", "step", "audio", "voice"}: one chat turn. A recorded question
                   (base64 16 kHz WAV) is written down by Amazon Transcribe; "audio" is the answer as base64 mp3
"""

import base64
import binascii
import json
import logging
import os
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import Literal

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator

from backend import config, ratelimit
from backend.agent import answer_question
from backend.languages import catalog, check_languages
from backend.listen import SAMPLE_RATE, QuestionAudioProblem, streaming_url, transcribe_question
from backend.pipeline import MAX_MINUTES, RecordingProblem, clip_key, make_recipe, new_job_id, recipe_key, recording_seconds, spoken_key
from backend.visual import frame_key
from backend.segments import build_segments
from backend.speak import synthesize, voice_language
from backend.transcribe import TranscribeFailed, transcript_key

JOB_ID = r"\d{8}-\d{6}-[0-9a-f]{6}"
LINK_LIFETIME_S = 3600
PUT_LIFETIME_S = 900
MAX_UPLOAD_BYTES = 200 * 1024 * 1024
CONTENT_TYPES = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".wav": "audio/wav",
    ".mp4": "video/mp4",
    ".webm": "audio/webm",  # recorded in the page by Chrome, Edge and Android
    ".ogg": "audio/ogg",  # recorded in the page by Firefox
}
RUNNING = {"transcribing", "writing", "clipping", "looking"}
STALLED_AFTER_S = 330  # Vercel stops a function after 300 s, and a job runs inside the request that started it
STALLED = "Making this recipe took longer than the 5 minutes the live site allows. Try a shorter recording."

app = FastAPI(title="Andaaz Se")
s3 = boto3.client("s3", region_name=config.AWS_REGION, config=Config(signature_version="s3v4"))

# How each job started by this server is doing. Status is also written to S3 so another server can follow it.
jobs: dict[str, dict] = {}
jobs_lock = threading.Lock()


def job_status_key(job_id: str) -> str:
    return f"jobs/{job_id}.json"


def set_job(job_id: str, payload: dict) -> None:
    jobs[job_id] = payload
    if not config.S3_BUCKET:
        return
    try:
        s3.put_object(
            Bucket=config.S3_BUCKET,
            Key=job_status_key(job_id),
            Body=json.dumps(payload).encode(),
            ContentType="application/json",
        )
    except Exception:
        logging.exception("Could not save status for job %s", job_id)


def read_job(job_id: str) -> dict | None:
    current = jobs.get(job_id)
    if current:
        return current
    if not config.S3_BUCKET or not re.fullmatch(JOB_ID, job_id):
        return None
    try:
        return json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=job_status_key(job_id))["Body"])
    except s3.exceptions.NoSuchKey:
        return None
    except (ClientError, json.JSONDecodeError, KeyError, TypeError):
        return None


def with_timing(current: dict) -> dict:
    """Add elapsed seconds so the page can show how long the job has been running."""
    payload = dict(current)
    now = time.time()
    if payload.get("started"):
        payload["elapsed_s"] = round(max(0.0, now - payload["started"]), 1)
    if payload.get("stage_started"):
        payload["stage_elapsed_s"] = round(max(0.0, now - payload["stage_started"]), 1)
    return payload


def live_status(current: dict | None) -> dict | None:
    """On Vercel a job whose request has outlived the function's time limit has stopped, so report it as failed."""
    if current and os.getenv("VERCEL") and current.get("status") in RUNNING:
        if time.time() - (current.get("started") or time.time()) > STALLED_AFTER_S:
            return {"status": "failed", "error": STALLED}
    return with_timing(current) if current else current


@app.middleware("http")
async def limit_daily_requests(request: Request, call_next):
    try:
        store = s3 if config.S3_BUCKET and os.getenv("VERCEL") else None
        ratelimit.enforce(request, store, config.S3_BUCKET if store else None)
    except HTTPException as error:
        return JSONResponse({"detail": error.detail}, status_code=error.status_code)
    return await call_next(request)


@app.middleware("http")
async def check_the_page_is_current(request: Request, call_next):
    """Browsers keep the page only until it changes, so a new deploy never pairs an old page with a new script."""
    response = await call_next(request)
    if response.headers.get("content-type", "").startswith("text/html"):
        response.headers["Cache-Control"] = "no-cache"
    return response


@app.get("/limit")
def daily_limit() -> dict:
    store = s3 if config.S3_BUCKET and os.getenv("VERCEL") else None
    return {**ratelimit.status(store, config.S3_BUCKET if store else None), "max_minutes": MAX_MINUTES}


@app.get("/languages")
def spoken_languages() -> dict:
    return {"languages": catalog()}


class NewUpload(BaseModel):
    filename: str


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400)

    @model_validator(mode="after")
    def question_has_words(self):
        self.question = self.question.strip()
        if not self.question:
            raise ValueError("Ask a question.")
        return self


class Spoken(BaseModel):
    text: str = Field(min_length=1, max_length=500)

    @model_validator(mode="after")
    def text_has_words(self):
        self.text = self.text.strip()
        if not self.text:
            raise ValueError("Nothing to speak.")
        return self


class Turn(BaseModel):
    question: str = Field(max_length=400)
    answer: str = Field(max_length=600)


class ChatTurn(BaseModel):
    question: str | None = Field(default=None, max_length=400)
    audio: str | None = Field(default=None, max_length=1_400_000)  # base64 WAV, about 30 seconds at 16 kHz
    language: Literal["auto", "kn-IN"] = "auto"
    history: list[Turn] = Field(default_factory=list, max_length=6)
    speak: bool = True
    cook_question: int | None = Field(default=None, ge=1, le=30)

    @model_validator(mode="after")
    def has_a_question(self):
        self.question = (self.question or "").strip() or None
        if not self.question and not self.audio and not self.cook_question:
            raise ValueError("Ask a question.")
        return self


class Listening(BaseModel):
    language: Literal["auto", "kn-IN"] = "auto"


class NewJob(BaseModel):
    job_id: str = Field(pattern=f"^{JOB_ID}$")
    languages: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def languages_are_supported(self):
        self.languages = check_languages(self.languages)
        return self


def link(key: str, method: str = "get_object", content_type: str | None = None, download_name: str | None = None) -> str:
    params = {"Bucket": config.S3_BUCKET, "Key": key}
    if content_type:
        params["ContentType"] = content_type
    if download_name:
        params["ResponseContentDisposition"] = f'attachment; filename="{download_name}"'
    lifetime = PUT_LIFETIME_S if method == "put_object" else LINK_LIFETIME_S
    return s3.generate_presigned_url(method, Params=params, ExpiresIn=lifetime)


@app.post("/upload-url")
def upload_url(upload: NewUpload) -> dict:
    require_bucket()
    extension = Path(upload.filename).suffix.lower()
    if extension not in CONTENT_TYPES:
        raise HTTPException(400, "Use an mp3, m4a, wav, mp4 or webm file.")
    job_id = new_job_id()
    content_type = CONTENT_TYPES[extension]
    return {
        "job_id": job_id,
        "upload_url": link(f"uploads/{job_id}/source{extension}", "put_object", content_type),
        "content_type": content_type,
    }


def require_bucket() -> None:
    if not config.S3_BUCKET:
        raise HTTPException(500, "S3_BUCKET is not set.")


@app.post("/jobs")
def start(job: NewJob, background: BackgroundTasks) -> dict:
    require_bucket()
    uploads = s3.list_objects_v2(Bucket=config.S3_BUCKET, Prefix=f"uploads/{job.job_id}/").get("Contents")
    if not uploads:
        raise HTTPException(404, "Upload the recording first.")
    if uploads[0].get("Size", 0) > MAX_UPLOAD_BYTES:
        raise HTTPException(400, "That recording is too large. Use a file under 200 MB.")
    try:
        s3.head_object(Bucket=config.S3_BUCKET, Key=recipe_key(job.job_id))
        set_job(job.job_id, {"status": "done"})
        return {"job_id": job.job_id}
    except s3.exceptions.ClientError:
        pass
    with jobs_lock:
        current = live_status(read_job(job.job_id))
        # A restart clears the in-memory job. A status left at writing or looking is then orphaned and can start again.
        orphaned = job.job_id not in jobs and current is not None and current.get("status") in RUNNING
        if current is None or current["status"] == "failed" or orphaned:
            started = time.time()
            set_job(job.job_id, {"status": "transcribing", "started": started, "stage_started": started})
            background.add_task(work, job.job_id, uploads[0]["Key"], job.languages, started)
    return {"job_id": job.job_id}


def work(job_id: str, recording_key: str, languages: list[str], started: float | None = None) -> None:
    try:
        with tempfile.TemporaryDirectory() as folder:
            recording = Path(folder) / Path(recording_key).name
            s3.download_file(config.S3_BUCKET, recording_key, str(recording))
            make_recipe(
                job_id,
                recording,
                recording_key,
                languages,
                Path(folder),
                lambda stage: set_job(job_id, {"status": stage, "started": started, "stage_started": time.time()}),
            )
        set_job(job_id, {"status": "done"})
    except RecordingProblem as problem:
        set_job(job_id, {"status": "failed", "error": str(problem)})
    except Exception:
        logging.exception("Job %s failed", job_id)
        set_job(job_id, {"status": "failed", "error": "Something went wrong on our side. Try again in a minute."})


@app.get("/jobs/{job_id}")
def status(job_id: str) -> dict:
    current = live_status(read_job(job_id))
    if current and current["status"] != "done":
        return current
    if not re.fullmatch(JOB_ID, job_id):
        raise HTTPException(404)
    try:
        recipe = json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=recipe_key(job_id))["Body"])
        clips = {step["n"]: link(clip_key(job_id, step["n"])) for step in recipe["steps"]}
        frames = {}
        for item in s3.list_objects_v2(Bucket=config.S3_BUCKET, Prefix=f"frames/{job_id}/").get("Contents") or []:
            name = Path(item["Key"]).stem
            if name.startswith("step-") and name[5:].isdigit():
                frames[int(name[5:])] = link(item["Key"])
        spoken = {}
        spoken_download = {}
        for item in s3.list_objects_v2(Bucket=config.S3_BUCKET, Prefix=f"spoken/{job_id}/").get("Contents") or []:
            name = Path(item["Key"]).stem
            if name.startswith("step-") and name[5:].isdigit():
                step_n = int(name[5:])
                spoken[step_n] = link(item["Key"])
                spoken_download[step_n] = link(item["Key"], download_name=f"step-{step_n}.mp3")
        uploads = s3.list_objects_v2(Bucket=config.S3_BUCKET, Prefix=f"uploads/{job_id}/").get("Contents") or []
        recording = link(uploads[0]["Key"]) if uploads else None
    except s3.exceptions.NoSuchKey:
        raise HTTPException(404) from None
    except (s3.exceptions.ClientError, KeyError, TypeError, json.JSONDecodeError):
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return {
        "status": "done",
        "job_id": job_id,
        "recipe": recipe,
        "clips": clips,
        "frames": frames,
        "spoken": spoken,
        "spoken_download": spoken_download,
        "recording": recording,
        "transcript": page_transcript(job_id),
    }


TRANSCRIPT_UNAVAILABLE = "(transcript unavailable, use the recipe and the cook words on each step)"
SAMPLE_RECIPE = Path(__file__).parent.parent / "frontend" / "sample" / "recipe.json"
SAMPLE_TRANSCRIPT = Path(__file__).parent / "sample_transcript.txt"


def transcript_text(job_id: str) -> str:
    try:
        transcript = json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=transcript_key(job_id))["Body"])
    except s3.exceptions.NoSuchKey:
        return TRANSCRIPT_UNAVAILABLE
    return "\n".join(str(segment) for segment in build_segments(transcript))


def page_transcript(job_id: str) -> str:
    """The timed lines that were fed into recipe generation, or empty if they cannot be loaded."""
    try:
        text = transcript_text(job_id)
    except Exception:
        logging.exception("Could not load the input transcript for job %s", job_id)
        return ""
    if not text or text == TRANSCRIPT_UNAVAILABLE:
        return ""
    return text


def finished_recipe(job_id: str) -> dict:
    """Load a finished recipe without signing clip links. Q&A does not need those URLs."""
    current = read_job(job_id)
    if current and current["status"] != "done":
        if current["status"] == "failed":
            raise HTTPException(404)
        raise HTTPException(400, "Wait until the recipe is ready.")
    if not re.fullmatch(JOB_ID, job_id):
        raise HTTPException(404)
    try:
        return json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=recipe_key(job_id))["Body"])
    except s3.exceptions.NoSuchKey:
        raise HTTPException(404) from None
    except (s3.exceptions.ClientError, KeyError, TypeError, json.JSONDecodeError):
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None


@app.post("/jobs/{job_id}/ask")
def ask_job(job_id: str, question: Question) -> dict:
    recipe = finished_recipe(job_id)
    try:
        answer = answer_question(question.question, recipe, transcript_text(job_id))
    except Exception:
        logging.exception("Question for job %s failed", job_id)
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return answer.model_dump()


@app.post("/sample/ask")
def ask_sample(question: Question) -> dict:
    sample = json.loads(SAMPLE_RECIPE.read_text(encoding="utf-8"))
    transcript = SAMPLE_TRANSCRIPT.read_text(encoding="utf-8")
    try:
        answer = answer_question(question.question, sample["recipe"], transcript)
    except Exception:
        logging.exception("Question for the sample recipe failed")
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return answer.model_dump()


def cook_question_text(recipe: dict, number: int) -> str:
    """Return one question for the cook. The number is 1 for the first question."""
    questions = recipe.get("questions_for_cook") or []
    if number > len(questions):
        raise HTTPException(422, "That cook question is not on this recipe.")
    text = str(questions[number - 1]).strip()
    if not text:
        raise HTTPException(422, "That cook question is not on this recipe.")
    return text[:400]


def chat_turn(turn: ChatTurn, recipe: dict, transcript: str) -> dict:
    """Write down a spoken question if there is one, answer it, and speak the answer when asked to."""
    question, heard = turn.question, None
    if turn.cook_question:
        question = cook_question_text(recipe, turn.cook_question)
    if turn.audio:
        try:
            audio = base64.b64decode(turn.audio, validate=True)
            question = transcribe_question(audio, turn.language)[:400].strip()
        except (binascii.Error, ValueError) as problem:
            message = str(problem) if isinstance(problem, QuestionAudioProblem) else "That recording didn't come through. Try again."
            raise HTTPException(422, message) from None
        except TranscribeFailed as failure:
            logging.warning("Spoken question failed: %s", failure)
            raise HTTPException(422, "Amazon Transcribe couldn't make out that question. Try again, closer to the phone, or type it.") from None
        except Exception:
            logging.exception("Spoken question failed")
            raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
        if not question:
            raise HTTPException(422, "I didn't catch a question. Tap the mic and try again, or type it.")
        heard = question
    try:
        answer = answer_question(question, recipe, transcript, history=[(item.question, item.answer) for item in turn.history])
    except Exception:
        logging.exception("Chat answer failed")
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    spoken, voice = None, voice_language(answer.answer) if turn.speak else None
    if voice:
        try:
            spoken = base64.b64encode(synthesize(answer.answer, voice)).decode()
        except Exception:
            logging.exception("Polly speech failed")  # the answer still shows; the page can read it out itself
            voice = None
    return {"question": question, "heard": heard, **answer.model_dump(), "audio": spoken, "voice": voice}


@app.post("/jobs/{job_id}/chat")
def chat_job(job_id: str, turn: ChatTurn) -> dict:
    recipe = finished_recipe(job_id)
    return chat_turn(turn, recipe, transcript_text(job_id))


@app.post("/sample/chat")
def chat_sample(turn: ChatTurn) -> dict:
    sample = json.loads(SAMPLE_RECIPE.read_text(encoding="utf-8"))
    return chat_turn(turn, sample["recipe"], SAMPLE_TRANSCRIPT.read_text(encoding="utf-8"))


@app.post("/listen-url")
def listen_url(listening: Listening) -> dict:
    try:
        return {"url": streaming_url(listening.language), "sample_rate": SAMPLE_RATE}
    except Exception:
        logging.exception("Signing the streaming link failed")
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None


@app.post("/speak")
def speak(spoken: Spoken) -> Response:
    try:
        audio = synthesize(spoken.text)
    except Exception:
        logging.exception("Polly speech failed")
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return Response(content=audio, media_type="audio/mpeg")


app.mount("/", StaticFiles(directory=Path(__file__).parent.parent / "frontend", html=True))
