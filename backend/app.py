"""The web app: serves frontend/ and the three routes its page uses.

    uvicorn backend.app:app

POST /upload-url   {"filename": "halwa.m4a"}
                   -> {"job_id", "upload_url", "content_type"}: the page PUTs the file to upload_url (presigned S3)
POST /jobs         {"job_id", "languages": ["en-IN", "hi-IN"]}
                   -> {"job_id"}: starts processing the uploaded file
GET  /jobs/{id}    -> {"status": "transcribing" | "writing" | "clipping"}
                   -> {"status": "done", "recipe": Recipe, "clips": {"1": url, "2": url}}
                   -> {"status": "failed", "error": "a message the cook can act on"}
                   -> 404 if there is no such job
POST /jobs/{id}/ask {"question"}
                   -> {"answer", "step"}: a grounded answer about that recipe
POST /sample/ask    {"question"}
                   -> {"answer", "step"}: a grounded answer about the sample recipe
"""

import json
import logging
import re
import tempfile
import threading
from pathlib import Path
from typing import Literal

import boto3
from botocore.config import Config
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator

from backend import config
from backend.agent import answer_question
from backend.pipeline import RecordingProblem, clip_key, make_recipe, new_job_id, recipe_key
from backend.segments import build_segments
from backend.transcribe import transcript_key

JOB_ID = r"\d{8}-\d{6}-[0-9a-f]{6}"
LINK_LIFETIME_S = 3600
PUT_LIFETIME_S = 900
MAX_UPLOAD_BYTES = 200 * 1024 * 1024
CONTENT_TYPES = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".wav": "audio/wav",
    ".mp4": "video/mp4",
}

app = FastAPI(title="Andaaz Se")
s3 = boto3.client("s3", region_name=config.AWS_REGION, config=Config(signature_version="s3v4"))

# How each job started by this server is doing. Finished recipes are read from S3, so their links outlive a restart.
jobs: dict[str, dict] = {}
jobs_lock = threading.Lock()


class NewUpload(BaseModel):
    filename: str


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400)


class NewJob(BaseModel):
    job_id: str = Field(pattern=f"^{JOB_ID}$")
    languages: list[Literal["en-IN", "hi-IN", "kn-IN"]] = Field(min_length=1)

    @model_validator(mode="after")
    def kannada_stays_on_its_own(self):
        if "kn-IN" in self.languages and self.languages != ["kn-IN"]:
            raise ValueError("Kannada has to be the only language")
        return self


def link(key: str, method: str = "get_object", content_type: str | None = None) -> str:
    params = {"Bucket": config.S3_BUCKET, "Key": key}
    if content_type:
        params["ContentType"] = content_type
    lifetime = PUT_LIFETIME_S if method == "put_object" else LINK_LIFETIME_S
    return s3.generate_presigned_url(method, Params=params, ExpiresIn=lifetime)


@app.post("/upload-url")
def upload_url(upload: NewUpload) -> dict:
    require_bucket()
    extension = Path(upload.filename).suffix.lower()
    if extension not in CONTENT_TYPES:
        raise HTTPException(400, "Use an mp3, m4a, wav or mp4 file.")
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
        jobs[job.job_id] = {"status": "done"}
        return {"job_id": job.job_id}
    except s3.exceptions.ClientError:
        pass
    with jobs_lock:
        current = jobs.get(job.job_id)
        if current is None or current["status"] == "failed":
            jobs[job.job_id] = {"status": "transcribing"}
            background.add_task(work, job.job_id, uploads[0]["Key"], job.languages)
    return {"job_id": job.job_id}


def work(job_id: str, recording_key: str, languages: list[str]) -> None:
    try:
        with tempfile.TemporaryDirectory() as folder:
            recording = Path(folder) / Path(recording_key).name
            s3.download_file(config.S3_BUCKET, recording_key, str(recording))
            make_recipe(job_id, recording, recording_key, languages, Path(folder), lambda stage: jobs[job_id].update(status=stage))
        jobs[job_id] = {"status": "done"}
    except RecordingProblem as problem:
        jobs[job_id] = {"status": "failed", "error": str(problem)}
    except Exception:
        logging.exception("Job %s failed", job_id)
        jobs[job_id] = {"status": "failed", "error": "Something went wrong on our side. Try again in a minute."}


@app.get("/jobs/{job_id}")
def status(job_id: str) -> dict:
    if job_id in jobs and jobs[job_id]["status"] != "done":
        return jobs[job_id]
    if not re.fullmatch(JOB_ID, job_id):
        raise HTTPException(404)
    try:
        recipe = json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=recipe_key(job_id))["Body"])
        clips = {step["n"]: link(clip_key(job_id, step["n"])) for step in recipe["steps"]}
    except s3.exceptions.NoSuchKey:
        raise HTTPException(404) from None
    except (s3.exceptions.ClientError, KeyError, TypeError, json.JSONDecodeError):
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return {"status": "done", "job_id": job_id, "recipe": recipe, "clips": clips}


def transcript_text(job_id: str) -> str:
    try:
        transcript = json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=transcript_key(job_id))["Body"])
    except s3.exceptions.NoSuchKey:
        return ""
    return "\n".join(str(segment) for segment in build_segments(transcript))


@app.post("/jobs/{job_id}/ask")
def ask_job(job_id: str, question: Question) -> dict:
    recipe = status(job_id)
    if recipe.get("status") != "done":
        raise HTTPException(400, "Wait until the recipe is ready.")
    try:
        answer = answer_question(question.question, recipe["recipe"], transcript_text(job_id))
    except Exception:
        logging.exception("Question for job %s failed", job_id)
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return answer.model_dump()


@app.post("/sample/ask")
def ask_sample(question: Question) -> dict:
    sample = json.loads((Path(__file__).parent.parent / "frontend" / "sample" / "recipe.json").read_text(encoding="utf-8"))
    try:
        answer = answer_question(question.question, sample["recipe"])
    except Exception:
        logging.exception("Question for the sample recipe failed")
        raise HTTPException(500, "Something went wrong on our side. Try again in a minute.") from None
    return answer.model_dump()


app.mount("/", StaticFiles(directory=Path(__file__).parent.parent / "frontend", html=True))
