from pydantic import BaseModel


class TweetUser(BaseModel):
    id: str
    name: str
    screen_name: str
    profile_image_url: str


class TweetData(BaseModel):
    id: str
    text: str
    created_at: str
    user: TweetUser
    favorite_count: int = 0
    retweet_count: int = 0
    reply_count: int = 0
    view_count: int | None = None
    is_retweet: bool = False
    is_quote: bool = False
    quoted_tweet_id: str | None = None
    media_urls: list[str] = []
    url: str  # direct link to tweet on X
