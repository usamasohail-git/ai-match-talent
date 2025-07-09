"""
Rate limiting middleware using slowapi.

Configurable per-endpoint rate limits with Redis-backed storage
for distributed deployments.
"""

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.config import get_settings

settings = get_settings()

# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[settings.RATE_LIMIT_DEFAULT],
    storage_uri=settings.REDIS_URL,
    strategy="fixed-window",
)
