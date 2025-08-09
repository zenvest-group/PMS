import time
from typing import Optional
from .db import redis_client
from .config import settings

# Simple fixed-window limiter (sufficient for OTA API usage here)

def allow_request(key: str, limit_per_sec: Optional[int] = None) -> bool:
    limit = limit_per_sec or settings.booking_rps_limit
    timestamp = int(time.time())
    redis_key = f"ratelimit:{key}:{timestamp}"
    with redis_client.pipeline() as pipe:
        pipe.incr(redis_key, 1)
        pipe.expire(redis_key, 2)
        count, _ = pipe.execute()
    return int(count) <= limit