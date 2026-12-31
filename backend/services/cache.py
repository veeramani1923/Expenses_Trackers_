import json
import logging
import os

import redis
from dotenv import load_dotenv
from redis.backoff import NoBackoff
from redis.retry import Retry

load_dotenv()
logger = logging.getLogger("uvicorn.error")

TTL = 300  # 5 minutes

client = redis.from_url(
    os.getenv("REDIS_URL"),
    decode_responses=True,
    socket_connect_timeout=1,
    socket_timeout=1,
    retry=Retry(NoBackoff(), 0),
)


def status_key(user_id: int, month: str):
    return f"budget_status:{user_id}:{month}"


def get_status_cache(user_id: int, month: str):
    try:
        data = client.get(status_key(user_id, month))
    except redis.RedisError:
        logger.warning("Redis is down, using database")
        return None
    if data is None:
        return None
    return json.loads(data)


def set_status_cache(user_id: int, month: str, result: list):
    try:
        client.set(status_key(user_id, month), json.dumps(result), ex=TTL)
    except redis.RedisError:
        logger.warning("Redis is down, result not cached")


def clear_status_cache(user_id: int):
    try:
        for key in client.scan_iter(f"budget_status:{user_id}:*"):
            client.delete(key)
    except redis.RedisError:
        logger.warning("Redis is down, cache not cleared")