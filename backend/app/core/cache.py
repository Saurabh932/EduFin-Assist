"""Fail-open asynchronous Redis caching helper for EduFin Assist."""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

from app.core.config import settings

logger = logging.getLogger("edufin.cache")

_redis_client: Any = None
_redis_unavailable: bool = False


def make_cache_key(namespace: str, *parts: Any) -> str:
    """Build a deterministic, compact Redis cache key."""
    raw = json.dumps(
        [str(part) if part is not None else "" for part in parts],
        separators=(",", ":"),
        ensure_ascii=True,
    )
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]
    return f"edufin:{namespace}:{digest}"


async def get_redis_client() -> Any | None:
    """Return a shared async Redis client, or None if disabled/unavailable."""
    global _redis_client, _redis_unavailable

    if not settings.cache_enabled or _redis_unavailable:
        return None

    if _redis_client is not None:
        return _redis_client

    try:
        import redis.asyncio as aioredis
    except ImportError:
        logger.warning("redis package not installed; caching disabled.")
        _redis_unavailable = True
        return None

    try:
        _redis_client = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=1.5,
            socket_timeout=1.5,
        )
        return _redis_client
    except Exception as exc:
        logger.warning("Unable to initialize Redis client: %s", exc)
        return None


async def cache_get_json(key: str) -> Any | None:
    """Fetch JSON value from Redis; returns None on miss or error."""
    client = await get_redis_client()
    if client is None:
        return None

    try:
        raw = await client.get(key)
        if raw is None:
            return None
        return json.loads(raw)
    except Exception as exc:
        logger.warning("Redis GET failed for %s: %s", key, exc)
        return None


async def cache_set_json(
    key: str,
    value: Any,
    ttl_seconds: int | None = None,
) -> bool:
    """Store JSON-serializable value in Redis with TTL; fails open on error."""
    client = await get_redis_client()
    if client is None:
        return False

    ttl = ttl_seconds if ttl_seconds is not None else settings.cache_ttl_seconds
    try:
        payload = json.dumps(value, default=str)
        await client.set(key, payload, ex=ttl)
        return True
    except Exception as exc:
        logger.warning("Redis SET failed for %s: %s", key, exc)
        return False


async def cache_delete_pattern(pattern: str) -> int:
    """Delete cached keys matching a glob pattern; fails open on error."""
    client = await get_redis_client()
    if client is None:
        return 0

    deleted = 0
    try:
        async for key in client.scan_iter(match=pattern):
            await client.delete(key)
            deleted += 1
    except Exception as exc:
        logger.debug("Redis invalidation failed for %s: %s", pattern, exc)
    return deleted


async def close_redis_client() -> None:
    """Close shared Redis connection during application shutdown."""
    global _redis_client, _redis_unavailable
    if _redis_client is not None:
        try:
            await _redis_client.aclose()
        except Exception as exc:
            logger.debug("Redis close failed: %s", exc)
        finally:
            _redis_client = None
    _redis_unavailable = False
