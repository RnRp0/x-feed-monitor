# X/Twitter Feed Monitor

Real-time X/Twitter feed monitor that displays tweets from followed accounts in a live scrolling feed.

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, twikit (unofficial X client)
- **Frontend**: React 18 (Vite)
- **Real-time**: Server-Sent Events (SSE) — backend polls X every 20 seconds
- **Deployment**: Railway

## Project Structure

```
/backend          — FastAPI application
  main.py         — App entry point, SSE endpoint, search
  twitter_client.py — twikit wrapper, polling logic
  models.py       — Pydantic models for tweets
/frontend         — React application (Vite)
  src/
    App.jsx       — Main app component
    components/   — Feed, TweetCard, SearchBar
    hooks/        — useEventSource, useAutoScroll
```

## Key Features

- Live scrolling feed of tweets from followed accounts
- Keyword search/filter across tweet text and usernames
- Click-to-open tweets on X
- Auto-scroll with manual override
- Engagement stats (likes, retweets, replies)

## Environment Variables

- `X_USERNAME` — X/Twitter username
- `X_EMAIL` — X/Twitter email
- `X_PASSWORD` — X/Twitter password
- `POLL_INTERVAL` — Seconds between X polls (default: 20)
- `VITE_API_URL` — Backend URL for frontend (default: http://localhost:8000)

## Development

```bash
# Backend
cd backend && pip install -r requirements.txt && uvicorn main:app --reload

# Frontend
cd frontend && npm install && npm run dev
```

## Conventions

- Python backend code only
- Keep dependencies minimal
- No unnecessary abstractions
