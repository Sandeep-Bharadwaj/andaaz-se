"""Allow a number of AWS-backed requests per UTC day for the whole site (RATE_LIMIT_PER_DAY, 10 by default)."""

import json
import os
import threading
from datetime import datetime, timezone

from fastapi import HTTPException, Request

LIMIT = int(os.getenv("RATE_LIMIT_PER_DAY", "10"))
LIMITED_PATHS = {"/upload-url", "/jobs", "/sample/ask", "/sample/chat", "/speak", "/listen-url"}

_memory = 0
_lock = threading.Lock()


def limited(request: Request) -> bool:
    if request.method != "POST" or LIMIT <= 0:
        return False
    path = request.url.path.rstrip("/") or "/"
    return path in LIMITED_PATHS or path.endswith(("/ask", "/chat"))


def _day() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _read_s3(s3, bucket: str) -> int:
    try:
        body = s3.get_object(Bucket=bucket, Key=f"rate/{_day()}.json")["Body"].read()
        return int(json.loads(body).get("count", 0))
    except s3.exceptions.NoSuchKey:
        return 0
    except Exception:
        return 0


def status(s3=None, bucket: str | None = None) -> dict:
    with _lock:
        used = _read_s3(s3, bucket) if s3 and bucket else _memory
    remaining = max(0, LIMIT - used) if LIMIT > 0 else None
    return {"limit": LIMIT, "used": used, "remaining": remaining, "day": _day()}


def enforce(request: Request, s3=None, bucket: str | None = None) -> None:
    if not limited(request):
        return
    global _memory
    with _lock:
        count = _read_s3(s3, bucket) if s3 and bucket else _memory
        if count >= LIMIT:
            raise HTTPException(429, f"This site allows {LIMIT} AWS requests a day for everyone. Try again tomorrow.")
        count += 1
        if s3 and bucket:
            s3.put_object(
                Bucket=bucket,
                Key=f"rate/{_day()}.json",
                Body=json.dumps({"count": count}).encode(),
                ContentType="application/json",
            )
        else:
            _memory = count


def reset() -> None:
    global _memory
    with _lock:
        _memory = 0
