"""Optional Redis short-lived response cache (otherwise no caching)."""
import json
import os


def get_cached(name: str):
    uri = os.getenv("REDIS_URL")
    if not uri:
        return None
    try:
        import redis
        with redis.Redis.from_url(uri, socket_connect_timeout=.3, socket_timeout=.3) as client:
            raw = client.get(name)
        return json.loads(raw) if raw else None
    except Exception:
        return None


def set_cached(name: str, value, ttl_seconds: int = 60):
    uri = os.getenv("REDIS_URL")
    if not uri:
        return
    try:
        import redis
        with redis.Redis.from_url(uri, socket_connect_timeout=.3, socket_timeout=.3) as client:
            client.setex(name, ttl_seconds, json.dumps(value))
    except Exception:
        return
