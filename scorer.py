import json
import re


def score_post(post: dict) -> tuple[float, dict]:
    """
    Score a post using hand-crafted heuristics.
    Returns (total_score, breakdown_dict).

    Higher score = better content worth reading.
    Each feature contributes a score between roughly -10 and +10.
    """
    breakdown = {}
    text = post.get("text", "")

    # --- Content quality signals ---

    # 1. Text length: very short posts are usually low effort
    text_len = len(text)
    if text_len > 280:
        breakdown["length"] = 3.0  # Long-form / thread, likely substantive
    elif text_len > 140:
        breakdown["length"] = 1.0
    elif text_len > 50:
        breakdown["length"] = 0.0
    else:
        breakdown["length"] = -2.0  # Very short, probably low effort

    # 2. Has links: linking to articles/papers/code is a quality signal
    if post.get("has_links"):
        breakdown["has_links"] = 3.0
    else:
        breakdown["has_links"] = 0.0

    # 3. Emoji density: lots of emojis = likely clickbait
    emoji_pattern = re.compile(
        "[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF"
        "\U00002702-\U000027B0\U0001FA00-\U0001FA6F"
        "\U0001FA70-\U0001FAFF]+",
        flags=re.UNICODE,
    )
    emoji_count = len(emoji_pattern.findall(text))
    if emoji_count > 5:
        breakdown["emoji_spam"] = -5.0
    elif emoji_count > 3:
        breakdown["emoji_spam"] = -2.0
    else:
        breakdown["emoji_spam"] = 0.0

    # 4. ALL CAPS ratio: shouting = clickbait
    if text_len > 0:
        caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text.replace(" ", "")), 1)
        if caps_ratio > 0.5:
            breakdown["caps_shouting"] = -4.0
        elif caps_ratio > 0.3:
            breakdown["caps_shouting"] = -1.0
        else:
            breakdown["caps_shouting"] = 0.0
    else:
        breakdown["caps_shouting"] = 0.0

    # 5. Clickbait phrases
    clickbait_phrases = [
        "you won't believe", "this changes everything", "thread 🧵",
        "a thread", "unpopular opinion", "hot take",
        "follow me", "follow back", "drop your",
        "like and rt", "like + rt", "rt if you",
        "🚨", "breaking", "just in",
    ]
    text_lower = text.lower()
    clickbait_hits = sum(1 for phrase in clickbait_phrases if phrase in text_lower)
    breakdown["clickbait_phrases"] = -2.0 * clickbait_hits

    # 6. Engagement bait patterns (asking for follows, RTs)
    engagement_bait_patterns = [
        r"follow me", r"follow back", r"f4f",
        r"drop your @", r"tag \d+ friends",
        r"like.{0,10}retweet", r"rt.{0,10}follow",
    ]
    bait_hits = sum(
        1 for p in engagement_bait_patterns if re.search(p, text_lower)
    )
    breakdown["engagement_bait"] = -3.0 * bait_hits

    # --- Engagement quality signals ---

    likes = post.get("likes", 0)
    retweets = post.get("retweets", 0)
    replies = post.get("replies", 0)
    quotes = post.get("quotes", 0)
    impressions = post.get("impressions", 1)  # avoid div by zero

    # 7. Reply-to-like ratio: high ratio = controversial, not quality
    if likes > 0:
        reply_like_ratio = replies / likes
        if reply_like_ratio > 1.0:
            breakdown["controversy"] = -3.0  # Way more replies than likes = ratio'd
        elif reply_like_ratio > 0.5:
            breakdown["controversy"] = -1.0
        else:
            breakdown["controversy"] = 0.0
    else:
        breakdown["controversy"] = 0.0

    # 8. Quote-to-retweet ratio: high = people are dunking on it
    if retweets > 10:
        quote_rt_ratio = quotes / retweets
        if quote_rt_ratio > 0.5:
            breakdown["dunked_on"] = -2.0
        else:
            breakdown["dunked_on"] = 0.0
    else:
        breakdown["dunked_on"] = 0.0

    # 9. Engagement rate (likes + retweets relative to impressions)
    if impressions > 0:
        eng_rate = (likes + retweets) / impressions
        if eng_rate > 0.05:
            breakdown["engagement_rate"] = 2.0  # High quality engagement
        elif eng_rate > 0.01:
            breakdown["engagement_rate"] = 1.0
        else:
            breakdown["engagement_rate"] = 0.0
    else:
        breakdown["engagement_rate"] = 0.0

    # 10. Author follower sanity check
    # Very high follower accounts with engagement-bait patterns are worse
    followers = post.get("author_followers", 0)
    if followers > 100000 and clickbait_hits > 0:
        breakdown["big_account_bait"] = -2.0
    else:
        breakdown["big_account_bait"] = 0.0

    # --- Calculate total ---
    total = sum(breakdown.values())

    return total, breakdown


def score_and_rank(posts: list[dict]) -> list[dict]:
    """Score all posts and return them sorted by score (highest first)."""
    scored = []
    for post in posts:
        total, breakdown = score_post(post)
        post["score"] = round(total, 2)
        post["score_breakdown"] = breakdown
        scored.append(post)

    scored.sort(key=lambda p: p["score"], reverse=True)
    return scored
