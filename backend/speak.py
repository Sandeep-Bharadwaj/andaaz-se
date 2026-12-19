"""Speak a short recipe answer with Amazon Polly."""

import boto3

from backend import config

VOICE_ID = "Kajal"
LANGUAGE_CODE = "en-IN"
ENGINES = ("generative", "neural")

polly = boto3.client("polly", region_name=config.AWS_REGION)
_cache: dict[str, bytes] = {}


def synthesize(text: str) -> bytes:
    """Return mp3 speech for `text`. The same sentence is billed only once per server run."""
    spoken = text.strip()
    if spoken in _cache:
        return _cache[spoken]
    last_error: Exception | None = None
    for engine in ENGINES:
        try:
            audio = polly.synthesize_speech(
                Text=spoken,
                VoiceId=VOICE_ID,
                Engine=engine,
                LanguageCode=LANGUAGE_CODE,
                OutputFormat="mp3",
            )["AudioStream"].read()
        except Exception as error:
            last_error = error
            continue
        _cache[spoken] = audio
        return audio
    raise last_error or RuntimeError("Polly gave no speech")
