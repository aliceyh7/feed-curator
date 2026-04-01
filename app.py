import json
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for

from fetcher import fetch_home_timeline, fetch_mock_posts
from models import (
    get_feedback_stats,
    get_scored_posts,
    init_db,
    save_feedback,
    save_post,
    save_score,
)
from scorer import score_and_rank

load_dotenv()

app = Flask(__name__)


@app.route("/")
def index():
    """Show the ranked feed."""
    posts = get_scored_posts(limit=50)
    stats = get_feedback_stats()
    return render_template("feed.html", posts=posts, stats=stats)


@app.route("/fetch", methods=["POST"])
def fetch():
    """Pull fresh posts from X, score them, and save to DB."""
    token = os.getenv("X_BEARER_TOKEN", "")

    if token:
        posts = fetch_home_timeline(max_results=50)
    else:
        # No API key — use mock data for testing
        posts = fetch_mock_posts()

    scored_posts = score_and_rank(posts)

    for post in scored_posts:
        breakdown = post.pop("score_breakdown", {})
        score = post.pop("score", 0)
        save_post(post)
        save_score(post["id"], score, json.dumps(breakdown))

    return redirect(url_for("index"))


@app.route("/feedback", methods=["POST"])
def feedback():
    """Save thumbs up / thumbs down feedback."""
    post_id = request.form.get("post_id")
    rating = int(request.form.get("rating", 0))

    if post_id and rating in (1, -1):
        save_feedback(post_id, rating)

    # Return JSON for AJAX calls
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"status": "ok", "post_id": post_id, "rating": rating})

    return redirect(url_for("index"))


@app.route("/stats")
def stats():
    """Simple stats endpoint."""
    return jsonify(get_feedback_stats())


if __name__ == "__main__":
    init_db()
    print("\n  Feed Curator running at http://localhost:5000")
    print("  Hit 'Fetch Posts' to pull content, then browse your ranked feed.\n")
    app.run(debug=True, port=5000)
