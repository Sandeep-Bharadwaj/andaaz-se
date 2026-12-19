"""Spoken questions for the recipe chat.

The page streams the microphone straight to Amazon Transcribe over a WebSocket, so the words appear while
the person is still speaking. This module signs that WebSocket link with the server's AWS credentials.

If streaming is not allowed or fails, the page sends the recorded question instead, and
`transcribe_question` runs a short Amazon Transcribe batch job on it.
"""

import io
import json
import time
import uuid
import wave

import boto3
from botocore.auth import SigV4QueryAuth
from botocore.awsrequest import AWSRequest

from backend import config
from backend.transcribe import TranscribeFailed, start_job, transcript_key

SAMPLE_RATE = 16_000  # the page sends 16 kHz, 16-bit, mono PCM
LINK_LIFETIME_S = 300  # Amazon Transcribe allows at most 5 minutes for a signed streaming link
LONGEST_QUESTION_S = 30
QUESTION_WAIT_S = 60
# "auto" lets Transcribe tell Hindi from English. Kannada can't be detected alongside them, so it is its own choice.
LANGUAGE_OPTIONS = {"auto": ["en-IN", "hi-IN"], "kn-IN": ["kn-IN"]}


class QuestionAudioProblem(ValueError):
    """Something about the recorded question that the person can fix. The page shows the message."""


def streaming_url(language: str, region: str | None = None) -> str:
    """A wss:// link that lets the browser stream one question to Amazon Transcribe for the next 5 minutes."""
    region = region or config.AWS_REGION
    credentials = boto3.Session().get_credentials()
    if credentials is None:
        raise RuntimeError("No AWS credentials to sign the streaming link")
    options = LANGUAGE_OPTIONS[language]
    params = {"media-encoding": "pcm", "sample-rate": str(SAMPLE_RATE)}
    if len(options) == 1:
        params["language-code"] = options[0]
    else:
        params["identify-language"] = "true"
        params["language-options"] = ",".join(options)
    request = AWSRequest(
        method="GET",
        url=f"https://transcribestreaming.{region}.amazonaws.com:8443/stream-transcription-websocket",
        params=params,
    )
    SigV4QueryAuth(credentials.get_frozen_credentials(), "transcribe", region, expires=LINK_LIFETIME_S).add_auth(request)
    return request.prepare().url.replace("https://", "wss://", 1)


def check_question_audio(audio: bytes) -> float:
    """The recorded question must be a short 16 kHz mono WAV, as the page makes it. Returns its length."""
    try:
        with wave.open(io.BytesIO(audio)) as recording:
            if recording.getnchannels() != 1 or recording.getsampwidth() != 2 or recording.getframerate() != SAMPLE_RATE:
                raise QuestionAudioProblem("That recording didn't come through. Try again.")
            seconds = recording.getnframes() / SAMPLE_RATE
    except (wave.Error, EOFError):
        raise QuestionAudioProblem("That recording didn't come through. Try again.") from None
    if seconds < 0.5:
        raise QuestionAudioProblem("I didn't hear a question. Tap the mic and try again.")
    if seconds > LONGEST_QUESTION_S + 1:
        raise QuestionAudioProblem(f"Keep a spoken question under {LONGEST_QUESTION_S} seconds.")
    return seconds


def transcribe_question(audio: bytes, language: str) -> str:
    """Write down a short spoken question with an Amazon Transcribe batch job. Returns "" if no words were heard."""
    check_question_audio(audio)
    s3 = boto3.client("s3", region_name=config.AWS_REGION)
    transcribe = boto3.client("transcribe", region_name=config.AWS_REGION)
    job_id = f"question-{time.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    key = f"questions/{job_id}.wav"
    s3.put_object(Bucket=config.S3_BUCKET, Key=key, Body=audio, ContentType="audio/wav")
    start_job(transcribe, config.S3_BUCKET, job_id, key, LANGUAGE_OPTIONS[language])
    deadline = time.monotonic() + QUESTION_WAIT_S
    while True:
        job = transcribe.get_transcription_job(TranscriptionJobName=job_id)["TranscriptionJob"]
        if job["TranscriptionJobStatus"] == "COMPLETED":
            break
        if job["TranscriptionJobStatus"] == "FAILED":
            raise TranscribeFailed(job.get("FailureReason", "no reason given"))
        if time.monotonic() > deadline:
            raise TranscribeFailed(f"the question took longer than {QUESTION_WAIT_S} seconds")
        time.sleep(1)
    transcript = json.load(s3.get_object(Bucket=config.S3_BUCKET, Key=transcript_key(job_id))["Body"])
    return " ".join(item["transcript"] for item in transcript["results"]["transcripts"]).strip()
