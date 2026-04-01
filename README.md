# Feed Curator

A personal recommendation system that pulls content from social media platforms, filters out clickbait and noise, and surfaces the posts actually worth your time.

## What it does

- Pulls posts from X (Twitter), with Reddit and HN coming later
- Scores each post using heuristic rules (later: ML ranking models)
- Shows you a clean, ranked feed with thumbs up/down feedback buttons
- Learns your preferences over time from your feedback

## Phase 1 (MVP)

- X API integration (home timeline)
- Heuristic-based scoring (penalize clickbait, boost quality)
- Simple Flask web UI with feedback collection
- SQLite database for posts and feedback

## Setup

### 1. Get X API credentials

1. Go to https://developer.x.com and create a developer account
2. Create a new project and app
3. Generate your API keys (Bearer Token is what we need)

### 2. Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Set environment variables

```bash
export X_BEARER_TOKEN="your_bearer_token_here"
```

Or create a `.env` file:

```
X_BEARER_TOKEN=your_bearer_token_here
```

### 4. Run

```bash
python app.py
```

Open http://localhost:5000 in your browser.

## Roadmap

- [ ] Phase 1: X API + heuristic scoring + feedback UI
- [ ] Phase 2: Add Reddit + HN, unified content schema
- [ ] Phase 3: Feature engineering + text embeddings + logistic regression
- [ ] Phase 4: Neural ranking model (two-tower)
- [ ] Phase 5: Candidate generation with FAISS
- [ ] Phase 6: Real frontend + deploy
- [ ] Phase 7: Exploration, explainability, adaptation
- [ ] Phase 8: Productize (browser extension, newsletter, multi-user)
