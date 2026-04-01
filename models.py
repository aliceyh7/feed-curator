import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "feed_curator.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS posts (
            id TEXT PRIMARY KEY,
            platform TEXT NOT NULL,
            author_username TEXT,
            author_name TEXT,
            author_followers INTEGER DEFAULT 0,
            text TEXT,
            url TEXT,
            created_at TEXT,
            likes INTEGER DEFAULT 0,
            retweets INTEGER DEFAULT 0,
            replies INTEGER DEFAULT 0,
            quotes INTEGER DEFAULT 0,
            impressions INTEGER DEFAULT 0,
            has_media INTEGER DEFAULT 0,
            has_links INTEGER DEFAULT 0,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id TEXT NOT NULL,
            rating INTEGER NOT NULL,  -- 1 = thumbs up, -1 = thumbs down
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );

        CREATE TABLE IF NOT EXISTS scores (
            post_id TEXT PRIMARY KEY,
            score REAL NOT NULL,
            score_breakdown TEXT,  -- JSON string with per-feature scores
            scored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );
    """)
    conn.commit()
    conn.close()


def save_post(post: dict):
    conn = get_db()
    conn.execute("""
        INSERT OR REPLACE INTO posts
        (id, platform, author_username, author_name, author_followers,
         text, url, created_at, likes, retweets, replies, quotes,
         impressions, has_media, has_links)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        post["id"], post["platform"], post["author_username"],
        post["author_name"], post.get("author_followers", 0),
        post["text"], post.get("url", ""), post.get("created_at", ""),
        post.get("likes", 0), post.get("retweets", 0),
        post.get("replies", 0), post.get("quotes", 0),
        post.get("impressions", 0), post.get("has_media", 0),
        post.get("has_links", 0),
    ))
    conn.commit()
    conn.close()


def save_score(post_id: str, score: float, breakdown: str):
    conn = get_db()
    conn.execute("""
        INSERT OR REPLACE INTO scores (post_id, score, score_breakdown)
        VALUES (?, ?, ?)
    """, (post_id, score, breakdown))
    conn.commit()
    conn.close()


def save_feedback(post_id: str, rating: int):
    conn = get_db()
    conn.execute("""
        INSERT INTO feedback (post_id, rating) VALUES (?, ?)
    """, (post_id, rating))
    conn.commit()
    conn.close()


def get_scored_posts(limit=50):
    conn = get_db()
    rows = conn.execute("""
        SELECT p.*, s.score, s.score_breakdown,
               (SELECT rating FROM feedback f
                WHERE f.post_id = p.id
                ORDER BY f.created_at DESC LIMIT 1) as user_rating
        FROM posts p
        JOIN scores s ON p.id = s.post_id
        ORDER BY s.score DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_feedback_stats():
    conn = get_db()
    stats = conn.execute("""
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END) as thumbs_up,
            SUM(CASE WHEN rating = -1 THEN 1 ELSE 0 END) as thumbs_down
        FROM feedback
    """).fetchone()
    conn.close()
    return dict(stats)
