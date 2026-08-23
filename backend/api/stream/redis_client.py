import redis
import json
from ...core.config import settings

def get_redis_client():
    """
    Returns a sync redis client for publishing.
    """
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

def publish_status(channel: str, status: str, data: dict = None):
    """
    Publishes a status message to the specified Redis channel.
    """
    r = get_redis_client()
    msg = {
        "status": status
    }
    if data:
        msg.update(data)
    r.publish(channel, json.dumps(msg))
