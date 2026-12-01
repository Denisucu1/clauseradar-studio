"""Progress event bus using Redis when available and falling back to in-memory storage locally."""
from __future__ import annotations

from collections import defaultdict
import json
import time
from typing import Any

from app.config import settings

_MEMORY_EVENTS: dict[int, list[dict[str, Any]]] = defaultdict(list)
_REDIS_UNAVAILABLE_UNTIL: float = 0.0


def _get_redis_client():
    global _REDIS_UNAVAILABLE_UNTIL
    if time.monotonic() < _REDIS_UNAVAILABLE_UNTIL:
        return None
    try:
        import redis

        client = redis.from_url(settings.redis_url, socket_connect_timeout=0.15, socket_timeout=0.15)
        client.ping()
        return client
    except Exception:
        _REDIS_UNAVAILABLE_UNTIL = time.monotonic() + 30.0
        return None


def record_progress(contract_id: int, percent: int, stage: str) -> None:
    """Save a live analysis progress event (e.g. 45% 'Splitting articles...')."""
    event = {"contract_id": contract_id, "percent": percent, "stage": stage}
    client = _get_redis_client()
    if client is not None:
        key = f"clauseradar:progress:{contract_id}"
        client.rpush(key, json.dumps(event))
        client.expire(key, 3600)
        return
    _MEMORY_EVENTS[contract_id].append(event)


def get_progress_events(contract_id: int) -> list[dict[str, Any]]:
    """Read recorded progress events for SSE streaming to the frontend."""
    client = _get_redis_client()
    if client is not None:
        key = f"clauseradar:progress:{contract_id}"
        raw_items = client.lrange(key, 0, -1)
        return [json.loads(item) for item in raw_items]
    return list(_MEMORY_EVENTS.get(contract_id, []))
