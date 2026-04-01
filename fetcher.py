import os
import requests

BEARER_TOKEN = os.getenv("X_BEARER_TOKEN", "")

BASE_URL = "https://api.x.com/2"


def _headers():
    return {"Authorization": f"Bearer {BEARER_TOKEN}"}


def fetch_home_timeline(max_results=50):
    """
    Fetch posts from your home timeline using X API v2.

    Note: The home timeline endpoint requires OAuth 2.0 User Context
    (user access token), not just a bearer token. For the MVP, you may
    want to start with fetching from specific users or a list instead.

    This function provides both approaches.
    """
    # ----- Approach A: Fetch from specific users you care about -----
    # This works with just a bearer token and is simpler for MVP.
    # Add usernames of accounts you follow and want to track.
    return fetch_from_users(get_tracked_users(), max_results_per_user=10)


def get_tracked_users():
    """
    Returns a list of X usernames to pull content from.
    Edit this list to match accounts you actually follow.
    """
    return [
        # Tech / AI
        "kaborohan",
        "elaborohan",
        # Add your own here — people you actually follow on X
        # "username1",
        # "username2",
    ]


def fetch_from_users(usernames: list, max_results_per_user=10):
    """Fetch recent tweets from a list of specific users."""
    all_posts = []

    for username in usernames:
        try:
            # First get the user ID
            user_resp = requests.get(
                f"{BASE_URL}/users/by/username/{username}",
                headers=_headers(),
            )
            if user_resp.status_code != 200:
                print(f"Could not find user {username}: {user_resp.status_code}")
                continue

            user_data = user_resp.json().get("data", {})
            user_id = user_data.get("id")
            if not user_id:
                continue

            # Then get their recent tweets
            params = {
                "max_results": min(max_results_per_user, 100),
                "tweet.fields": "created_at,public_metrics,entities,attachments",
                "user.fields": "name,username,public_metrics",
                "expansions": "author_id",
            }

            tweets_resp = requests.get(
                f"{BASE_URL}/users/{user_id}/tweets",
                headers=_headers(),
                params=params,
            )

            if tweets_resp.status_code != 200:
                print(f"Could not fetch tweets for {username}: {tweets_resp.status_code}")
                continue

            tweets_data = tweets_resp.json()
            tweets = tweets_data.get("data", [])

            # Get author info from includes
            authors = {}
            for user in tweets_data.get("includes", {}).get("users", []):
                authors[user["id"]] = user

            for tweet in tweets:
                author = authors.get(tweet.get("author_id"), user_data)
                metrics = tweet.get("public_metrics", {})
                entities = tweet.get("entities", {})

                post = {
                    "id": f"x_{tweet['id']}",
                    "platform": "x",
                    "author_username": author.get("username", username),
                    "author_name": author.get("name", ""),
                    "author_followers": author.get("public_metrics", {}).get("followers_count", 0),
                    "text": tweet.get("text", ""),
                    "url": f"https://x.com/{username}/status/{tweet['id']}",
                    "created_at": tweet.get("created_at", ""),
                    "likes": metrics.get("like_count", 0),
                    "retweets": metrics.get("retweet_count", 0),
                    "replies": metrics.get("reply_count", 0),
                    "quotes": metrics.get("quote_count", 0),
                    "impressions": metrics.get("impression_count", 0),
                    "has_media": 1 if tweet.get("attachments", {}).get("media_keys") else 0,
                    "has_links": 1 if entities.get("urls") else 0,
                }
                all_posts.append(post)

        except Exception as e:
            print(f"Error fetching {username}: {e}")
            continue

    return all_posts


# ----- For testing without API credentials -----

def fetch_mock_posts():
    """Returns fake posts so you can test the UI and scoring without API keys."""
    return [
        {
            "id": "x_mock_1",
            "platform": "x",
            "author_username": "goodengineer",
            "author_name": "Good Engineer",
            "author_followers": 12000,
            "text": "Here's a deep dive into how we reduced p99 latency by 40% at our service by switching from JSON to protobuf for internal RPCs. Thread below with benchmarks and gotchas we hit along the way.",
            "url": "https://x.com/goodengineer/status/1",
            "created_at": "2026-03-31T10:00:00Z",
            "likes": 340, "retweets": 89, "replies": 45, "quotes": 12,
            "impressions": 15000, "has_media": 0, "has_links": 1,
        },
        {
            "id": "x_mock_2",
            "platform": "x",
            "author_username": "clickbaitking",
            "author_name": "BREAKING NEWS GUY",
            "author_followers": 500000,
            "text": "🚨🚨🚨 YOU WON'T BELIEVE WHAT JUST HAPPENED!!! This changes EVERYTHING about AI!!! 🔥🔥🔥 RT if you agree!!!",
            "url": "https://x.com/clickbaitking/status/2",
            "created_at": "2026-03-31T09:00:00Z",
            "likes": 5000, "retweets": 2000, "replies": 50, "quotes": 10,
            "impressions": 500000, "has_media": 0, "has_links": 0,
        },
        {
            "id": "x_mock_3",
            "platform": "x",
            "author_username": "mlresearcher",
            "author_name": "ML Researcher",
            "author_followers": 8000,
            "text": "New paper from our team: we show that simple linear probes on frozen LLM embeddings match fine-tuned models on 7/10 classification benchmarks. Implications for efficient deployment are significant. Paper: https://arxiv.org/example",
            "url": "https://x.com/mlresearcher/status/3",
            "created_at": "2026-03-31T08:00:00Z",
            "likes": 120, "retweets": 45, "replies": 30, "quotes": 8,
            "impressions": 8000, "has_media": 0, "has_links": 1,
        },
        {
            "id": "x_mock_4",
            "platform": "x",
            "author_username": "hotposter",
            "author_name": "Hot Takes Daily",
            "author_followers": 200000,
            "text": "Unpopular opinion: if you're not working 80 hours a week you don't deserve success. Period.",
            "url": "https://x.com/hotposter/status/4",
            "created_at": "2026-03-31T07:00:00Z",
            "likes": 8000, "retweets": 1500, "replies": 3000, "quotes": 500,
            "impressions": 300000, "has_media": 0, "has_links": 0,
        },
        {
            "id": "x_mock_5",
            "platform": "x",
            "author_username": "saborohan",
            "author_name": "Systems Architect",
            "author_followers": 3000,
            "text": "Spent the weekend building a recommendation system for my own social feeds. Surprisingly, a simple logistic regression on hand-crafted features (text length, emoji ratio, engagement quality) already filters out 80% of the noise. Here's the code.",
            "url": "https://x.com/saborohan/status/5",
            "created_at": "2026-03-31T06:00:00Z",
            "likes": 85, "retweets": 20, "replies": 15, "quotes": 5,
            "impressions": 4000, "has_media": 0, "has_links": 1,
        },
        {
            "id": "x_mock_6",
            "platform": "x",
            "author_username": "cryptobro",
            "author_name": "💎🙌 TO THE MOON",
            "author_followers": 90000,
            "text": "Just mass liked 50 posts, follow me back!! 🚀🚀 Drop your @ below 👇👇👇 LIKE + RT for a follow back!!! Let's grow together!! 💪💪",
            "url": "https://x.com/cryptobro/status/6",
            "created_at": "2026-03-31T05:00:00Z",
            "likes": 12000, "retweets": 8000, "replies": 5000, "quotes": 20,
            "impressions": 600000, "has_media": 0, "has_links": 0,
        },
        {
            "id": "x_mock_7",
            "platform": "x",
            "author_username": "techwriter",
            "author_name": "Tech Writer",
            "author_followers": 15000,
            "text": "I wrote a comprehensive guide on setting up a production-ready Kubernetes cluster from scratch. Covers networking, storage, monitoring, and common pitfalls. Took me 3 weeks to put together.",
            "url": "https://x.com/techwriter/status/7",
            "created_at": "2026-03-31T04:00:00Z",
            "likes": 200, "retweets": 60, "replies": 25, "quotes": 10,
            "impressions": 10000, "has_media": 0, "has_links": 1,
        },
    ]
