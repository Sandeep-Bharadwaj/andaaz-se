"""Run the pipeline on one recording. For now it stops at timed segments.

    python -m backend.pipeline recording.m4a
    python -m backend.pipeline recording.m4a --languages kn-IN
"""

import argparse
import json
import secrets
import sys
import time
from pathlib import Path

import boto3
from boto3.exceptions import Boto3Error
from botocore.exceptions import BotoCoreError, ClientError

from backend import config
from backend.segments import build_segments
from backend.transcribe import (
    MEDIA_FORMATS,
    language_mix,
    start_job,
    transcript_key,
    upload_recording,
    wait_for_job,
)


def transcribe_recording(recording: Path, languages: list[str]) -> dict:
    """Upload and transcribe a recording, and keep the raw transcript in output/{job_id}/."""
    s3 = boto3.client("s3", region_name=config.AWS_REGION)
    transcribe = boto3.client("transcribe", region_name=config.AWS_REGION)
    job_id = f"{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"

    recording_key = upload_recording(s3, config.S3_BUCKET, job_id, recording)
    print(f"Uploaded to s3://{config.S3_BUCKET}/{recording_key}")

    start_job(transcribe, config.S3_BUCKET, job_id, recording_key, languages)
    print(f"Transcribing {' + '.join(languages)} (job {job_id})...")
    wait_for_job(transcribe, job_id)

    path = Path("output") / job_id / "transcript.json"
    path.parent.mkdir(parents=True)
    s3.download_file(config.S3_BUCKET, transcript_key(job_id), str(path))
    print(f"Saved raw transcript to {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    # Windows can't print Hindi to a pipe or file in its default encoding.
    sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Turn a cooking recording into timed segments.")
    parser.add_argument("recording", type=Path, help="mp3, m4a, wav or mp4 file")
    parser.add_argument(
        "--languages",
        default=config.TRANSCRIBE_LANGUAGES,
        help="comma-separated language codes (default: %(default)s)",
    )
    args = parser.parse_args()

    if not args.recording.is_file():
        parser.error(f"file not found: {args.recording}")
    if args.recording.suffix.lower().lstrip(".") not in MEDIA_FORMATS:
        parser.error(f"unsupported format, use one of: {', '.join(sorted(MEDIA_FORMATS))}")
    if not config.S3_BUCKET:
        parser.error("S3_BUCKET is not set, see .env.example")

    try:
        transcript = transcribe_recording(args.recording, args.languages.split(","))
    except (Boto3Error, BotoCoreError, ClientError, RuntimeError) as error:
        sys.exit(f"Stopped: {error}")

    mix = ", ".join(f"{code} {share:.0%}" for code, share in language_mix(transcript).items())
    if mix:
        print(f"Languages heard: {mix}")
    print()
    for segment in build_segments(transcript):
        print(segment)


if __name__ == "__main__":
    main()
