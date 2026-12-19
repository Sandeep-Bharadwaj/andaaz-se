"""Upload a recording to S3 and transcribe it with Amazon Transcribe (batch)."""

import time
from pathlib import Path

from backend.languages import check_languages

# Everything a Transcribe batch job accepts
MEDIA_FORMATS = {"amr", "flac", "m4a", "mp3", "mp4", "ogg", "wav", "webm"}


def upload_recording(s3, bucket: str, job_id: str, recording: Path) -> str:
    """Store the recording in S3 and return its key."""
    key = f"uploads/{job_id}/source{recording.suffix.lower()}"
    s3.upload_file(str(recording), bucket, key)
    return key


def transcript_key(job_id: str) -> str:
    return f"transcripts/{job_id}.json"


def start_job(client, bucket: str, job_id: str, recording_key: str, languages: list[str]) -> None:
    """Start a batch job that writes its transcript to our own bucket.

    One language starts a single-language job. Several languages use mixed
    identification, which only works for languages Transcribe can detect together.
    """
    languages = check_languages(languages)
    if len(languages) == 1:
        language_settings = {"LanguageCode": languages[0]}
    else:
        language_settings = {"IdentifyMultipleLanguages": True, "LanguageOptions": languages}

    client.start_transcription_job(
        TranscriptionJobName=job_id,
        Media={"MediaFileUri": f"s3://{bucket}/{recording_key}"},
        MediaFormat=Path(recording_key).suffix.lstrip("."),
        OutputBucketName=bucket,
        OutputKey=transcript_key(job_id),
        **language_settings,
    )


MAX_WAIT_S = 20 * 60


class TranscribeFailed(RuntimeError):
    """Amazon Transcribe could not read the recording. Every reason it documents is about the file."""


def wait_for_job(client, job_id: str) -> None:
    deadline = time.monotonic() + MAX_WAIT_S
    while True:
        job = client.get_transcription_job(TranscriptionJobName=job_id)["TranscriptionJob"]
        if job["TranscriptionJobStatus"] == "COMPLETED":
            return
        if job["TranscriptionJobStatus"] == "FAILED":
            raise TranscribeFailed(job.get("FailureReason", "no reason given"))
        if time.monotonic() > deadline:
            raise TranscribeFailed("it took longer than 20 minutes")
        time.sleep(5)


def language_mix(transcript: dict) -> dict[str, float]:
    """Share of speech time per language, e.g. {"hi-IN": 0.75, "en-IN": 0.25}."""
    seconds = {
        entry["language_code"]: entry["duration_in_seconds"]
        for entry in transcript["results"].get("language_codes", [])
    }
    total = sum(seconds.values())
    if not total:
        return {}
    return {code: round(spoken / total, 2) for code, spoken in seconds.items()}
