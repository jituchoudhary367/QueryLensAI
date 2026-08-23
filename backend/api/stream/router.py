import asyncio
import json
import redis.asyncio as redis_async
from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse
from ...core.config import settings

router = APIRouter()

# Global counter for SSE connections
from prometheus_client import Gauge
sse_active_connections = Gauge('sse_active_connections', 'Number of active SSE connections')

@router.get("/{channel_id}")
async def stream_status(channel_id: str):
    """
    Subscribes to a Redis channel and yields events to the SSE client.
    """
    async def event_generator():
        r = redis_async.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        pubsub = r.pubsub()
        await pubsub.subscribe(channel_id)
        sse_active_connections.inc()
        
        try:
            while True:
                # Get message
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message is not None:
                    # message['data'] is the JSON string we published
                    yield {
                        "event": "message",
                        "id": channel_id,
                        "data": message['data']
                    }
                    
                    # Optional: auto-disconnect logic if done or error
                    try:
                        data = json.loads(message['data'])
                        if data.get('status') in ['done', 'error', 'failed', 'refresh_complete']:
                            # Let it yield, then break
                            break
                    except:
                        pass
                
                # Check for client disconnect
                await asyncio.sleep(0.1)
                
        finally:
            await pubsub.unsubscribe(channel_id)
            await r.aclose()
            sse_active_connections.dec()

    return EventSourceResponse(event_generator())
