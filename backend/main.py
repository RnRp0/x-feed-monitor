import asyncio
import json
import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from models import TweetData
from twitter_client import TwitterPoller

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="X Feed Monitor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

poller = TwitterPoller()


@app.on_event("startup")
async def startup():
    interval = int(os.environ.get("POLL_INTERVAL", "20"))
    asyncio.create_task(poller.start_polling(interval=interval))


@app.on_event("shutdown")
async def shutdown():
    poller.stop_polling()


@app.get("/api/tweets")
async def get_tweets(
    q: str = Query(default="", description="Search query"),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[TweetData]:
    """Return recent tweets, optionally filtered by keyword."""
    if q:
        return poller.search_tweets(q, limit=limit)
    return poller.get_recent_tweets(limit=limit)


@app.get("/api/stream")
async def stream_tweets():
    """SSE endpoint streaming new tweets in real time."""

    async def event_generator():
        queue = poller.subscribe()
        try:
            while True:
                tweet: TweetData = await queue.get()
                yield {
                    "event": "tweet",
                    "data": json.dumps(tweet.model_dump()),
                }
        except asyncio.CancelledError:
            poller.unsubscribe(queue)
            raise

    return EventSourceResponse(event_generator())


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "authenticated": poller._authenticated,
        "tweet_count": len(poller.tweets),
        "subscriber_count": len(poller.subscribers),
    }
