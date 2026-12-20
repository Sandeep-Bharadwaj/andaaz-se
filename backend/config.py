"""Settings, read from the environment or a .env file."""

import os

from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET")
TRANSCRIBE_LANGUAGES = os.getenv("TRANSCRIBE_LANGUAGES", "en-IN,hi-IN")
WHISPER_MODEL = os.getenv("WHISPER_MODEL") or "small"
MODEL_ID = os.getenv("MODEL_ID") or "global.anthropic.claude-haiku-5-5"
QA_MODEL_ID = os.getenv("QA_MODEL_ID") or "global.anthropic.claude-haiku-5-5"
VISION_MODEL_ID = os.getenv("VISION_MODEL_ID") or "global.anthropic.claude-haiku-5-5"
VISION_REGION = os.getenv("VISION_REGION") or AWS_REGION
