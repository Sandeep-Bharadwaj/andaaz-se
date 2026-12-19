"""Speak a short recipe answer with Amazon Polly."""

import re

import boto3

from backend import config

VOICE_ID = "Kajal"
LANGUAGE_CODE = "en-IN"
ENGINES = ("generative", "neural")

polly = boto3.client("polly", region_name=config.AWS_REGION)
_cache: dict[tuple[str, str], bytes] = {}


def voice_language(text: str) -> str | None:
    """The language Kajal should read `text` in, or None for Kannada, which Polly has no voice for."""
    if re.search("[\u0c80-\u0cff]", text):
        return None
    if re.search("[\u0900-\u097f]", text):
        return "hi-IN"
    return LANGUAGE_CODE


def synthesize(text: str, language_code: str = LANGUAGE_CODE) -> bytes:
    """Return mp3 speech for `text`. The same sentence is billed only once per server run."""
    spoken = text.strip()
    if (language_code, spoken) in _cache:
        return _cache[(language_code, spoken)]
    last_error: Exception | None = None
    for engine in ENGINES:
        try:
            audio = polly.synthesize_speech(
                Text=spoken,
                VoiceId=VOICE_ID,
                Engine=engine,
                LanguageCode=language_code,
                OutputFormat="mp3",
            )["AudioStream"].read()
        except Exception as error:
            last_error = error
            continue
        _cache[(language_code, spoken)] = audio
        return audio
    raise last_error or RuntimeError("Polly gave no speech")
