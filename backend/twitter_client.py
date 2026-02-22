import asyncio
import json
import logging
import os
from collections import deque

from twikit import Client

from models import TweetData, TweetUser

logger = logging.getLogger(__name__)

COOKIES_FILE = "cookies.json"
MAX_TWEETS = 500  # max tweets kept in memory


class TwitterPoller:
    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/133.0.0.0 Safari/537.36"
    )

    def __init__(self):
        self.client = Client(language="en-US", user_agent=self.USER_AGENT)
        self.tweets: deque[TweetData] = deque(maxlen=MAX_TWEETS)
        self.seen_ids: set[str] = set()
        self.subscribers: list[asyncio.Queue] = []
        self._running = False
        self._authenticated = False

    async def authenticate(self):
        if os.path.exists(COOKIES_FILE):
            logger.info("Loading cookies from file")
            # Support both twikit's native format and raw browser cookie dicts
            with open(COOKIES_FILE, "r") as f:
                data = json.load(f)
            if isinstance(data, dict):
                self.client.set_cookies(data)
            else:
                self.client.load_cookies(COOKIES_FILE)
            self._authenticated = True
            logger.info("Authenticated with X via cookies")
            return

        username = os.environ.get("X_USERNAME", "")
        email = os.environ.get("X_EMAIL", "")
        password = os.environ.get("X_PASSWORD", "")

        if not all([username, email, password]):
            raise RuntimeError(
                "No cookies.json found and X credentials not set. "
                "Run: python3 login_helper.py  to generate cookies.json"
            )

        logger.info("Logging in with credentials")
        await self.client.login(
            auth_info_1=username,
            auth_info_2=email,
            password=password,
        )
        self.client.save_cookies(COOKIES_FILE)
        self._authenticated = True
        logger.info("Authenticated with X")

    def _parse_tweet(self, tweet) -> TweetData:
        user = tweet.user
        view_count = None
        if tweet.view_count is not None:
            try:
                view_count = int(tweet.view_count)
            except (ValueError, TypeError):
                pass

        media_urls = []
        if tweet.media:
            for m in tweet.media:
                url = getattr(m, "media_url_https", None) or getattr(m, "url", None)
                if url:
                    media_urls.append(url)

        return TweetData(
            id=tweet.id,
            text=tweet.text or "",
            created_at=tweet.created_at or "",
            user=TweetUser(
                id=user.id,
                name=user.name or "",
                screen_name=user.screen_name or "",
                profile_image_url=user.profile_image_url or "",
            ),
            favorite_count=tweet.favorite_count or 0,
            retweet_count=tweet.retweet_count or 0,
            reply_count=tweet.reply_count or 0,
            view_count=view_count,
            is_retweet=tweet.retweeted_tweet is not None,
            is_quote=tweet.is_quote_status or False,
            quoted_tweet_id=tweet.quote.id if tweet.quote else None,
            media_urls=media_urls,
            url=f"https://x.com/{user.screen_name}/status/{tweet.id}",
        )

    async def poll_once(self) -> list[TweetData]:
        """Fetch latest timeline and return only new tweets."""
        try:
            timeline = await self.client.get_latest_timeline(count=20)
        except Exception:
            logger.exception("Failed to fetch timeline")
            return []

        new_tweets = []
        for tweet in timeline:
            if tweet.id not in self.seen_ids:
                parsed = self._parse_tweet(tweet)
                self.seen_ids.add(tweet.id)
                self.tweets.appendleft(parsed)
                new_tweets.append(parsed)

        # Cap seen_ids to prevent unbounded growth
        if len(self.seen_ids) > MAX_TWEETS * 2:
            current_ids = {t.id for t in self.tweets}
            self.seen_ids = current_ids

        return new_tweets

    async def start_polling(self, interval: int = 20):
        """Poll X on an interval and push new tweets to subscribers."""
        if not self._authenticated:
            await self.authenticate()

        self._running = True
        logger.info("Starting polling loop (interval=%ds)", interval)

        # Initial fetch
        new_tweets = await self.poll_once()
        logger.info("Initial fetch: %d tweets", len(new_tweets))
        for tweet in new_tweets:
            await self._broadcast(tweet)

        while self._running:
            await asyncio.sleep(interval)
            new_tweets = await self.poll_once()
            if new_tweets:
                logger.info("Fetched %d new tweets", len(new_tweets))
            for tweet in new_tweets:
                await self._broadcast(tweet)

    def stop_polling(self):
        self._running = False

    async def _broadcast(self, tweet: TweetData):
        dead = []
        for q in self.subscribers:
            try:
                q.put_nowait(tweet)
            except asyncio.QueueFull:
                dead.append(q)
        for q in dead:
            self.subscribers.remove(q)

    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=200)
        self.subscribers.append(q)
        return q

    def unsubscribe(self, q: asyncio.Queue):
        if q in self.subscribers:
            self.subscribers.remove(q)

    def get_recent_tweets(self, limit: int = 50) -> list[TweetData]:
        return list(self.tweets)[:limit]

    def search_tweets(self, query: str, limit: int = 50) -> list[TweetData]:
        query_lower = query.lower()
        results = []
        for tweet in self.tweets:
            if (
                query_lower in tweet.text.lower()
                or query_lower in tweet.user.name.lower()
                or query_lower in tweet.user.screen_name.lower()
            ):
                results.append(tweet)
                if len(results) >= limit:
                    break
        return results
