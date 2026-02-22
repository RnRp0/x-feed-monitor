# X/Twitter Feed Monitor

Real-time feed monitor that displays tweets from accounts you follow in a dark-themed scrolling UI.

## Features

- Live scrolling feed via Server-Sent Events
- Keyword search/filter across tweet text and usernames
- Click any tweet to open it on X
- Auto-scroll with manual override
- Engagement stats (likes, retweets, replies)

## Prerequisites

- Python 3.11+
- Node.js 18+
- An X/Twitter account

## Setup

### 1. Clone and configure

```bash
git clone <repo-url>
cd x-feed-monitor
cp .env.example .env
# Edit .env with your X/Twitter credentials
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r ../requirements.txt
uvicorn main:app --reload
```

Backend runs on http://localhost:8000

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on http://localhost:5173

## Deploy to Railway

### Option A: Monorepo (recommended)

1. Connect your GitHub repo to Railway
2. Create two services in a Railway project:

**Backend service:**
- Root directory: `/backend`
- Build: `pip install -r ../requirements.txt`
- Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Set env vars: `X_USERNAME`, `X_EMAIL`, `X_PASSWORD`

**Frontend service:**
- Root directory: `/frontend`
- Build: `npm install && npm run build`
- Start: `npx serve dist -s -l $PORT`
- Set env var: `VITE_API_URL` to your backend Railway URL

### Option B: Using railway.toml

The included `railway.toml` configures the backend service. Deploy each directory as a separate Railway service.

## Architecture

```
Browser <--SSE--> FastAPI <--poll every 20s--> X/Twitter (via twikit)
```

The backend authenticates with X using twikit, polls the home timeline every 20 seconds, and streams new tweets to connected clients via SSE. The React frontend consumes the SSE stream and renders tweets in a dark-themed scrolling feed.
