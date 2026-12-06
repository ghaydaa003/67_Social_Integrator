"""
db/database.py  (Person 2)

Everything that touches the database lives here (Agreement 2).
Style: plain functions + the built-in sqlite3 library + hand-written SQL.
Each function opens the database, runs its SQL, and closes it.

Functions:
    create_table()                      -> make the table if it doesn't exist
    save_posts(posts)                   -> save posts, skip duplicates, return how many were new
    get_posts(platform, author, date_from, date_to) -> list of posts, newest first
    get_authors()                       -> list of author names, A-Z
"""

import json
import sqlite3
from datetime import datetime, timezone

from config import DATABASE_FILE


def _connect():
    """Open the database. row_factory lets us read columns by name: row["author"]."""
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    """Create the posts table once. 'IF NOT EXISTS' makes it safe to run every start-up."""
    conn = _connect()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS posts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            platform    TEXT NOT NULL,
            post_id     TEXT NOT NULL,
            author      TEXT,
            content     TEXT,
            timestamp   TEXT NOT NULL,
            post_url    TEXT,
            media       TEXT,
            fetched_at  TEXT,
            UNIQUE (platform, post_id)
        )
        """
    )
    conn.commit()
    conn.close()


def save_posts(posts):
    """
    Save a list of posts (Agreement 1 format).
    UNIQUE (platform, post_id) + INSERT OR IGNORE = a post we already have is skipped.
    Returns the number of NEW posts that were actually saved.
    """
    conn = _connect()
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_count = 0

    for post in posts:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO posts
                (platform, post_id, author, content, timestamp, post_url, media, fetched_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                post.get("platform", ""),
                post.get("post_id", ""),
                post.get("author", ""),
                post.get("content", ""),
                post.get("timestamp", ""),
                post.get("post_url", ""),
                json.dumps(post.get("media", [])),  # list -> JSON text
                fetched_at,
            ),
        )
        # rowcount is 1 if the row was inserted, 0 if it was ignored (duplicate)
        new_count += cursor.rowcount

    conn.commit()
    conn.close()
    return new_count


def get_posts(platform=None, author=None, date_from=None, date_to=None):
    """
    Read posts, newest first. Every filter is optional (None or "" = no filter).
    Dates are text 'YYYY-MM-DD'; date_to includes that whole day.
    """
    sql = "SELECT * FROM posts WHERE 1 = 1"  # '1 = 1' lets us add 'AND ...' below
    values = []

    # Add a condition only for filters the user filled in.
    # '?' placeholders keep user input out of the SQL text (prevents SQL injection).
    if platform:
        sql += " AND platform = ?"
        values.append(platform)
    if author:
        sql += " AND author = ?"
        values.append(author)
    if date_from:
        sql += " AND timestamp >= ?"
        values.append(date_from + "T00:00:00Z")
    if date_to:
        sql += " AND timestamp <= ?"
        values.append(date_to + "T23:59:59Z")

    sql += " ORDER BY timestamp DESC"

    conn = _connect()
    rows = conn.execute(sql, values).fetchall()
    conn.close()

    # Turn each database row back into a post dictionary (Agreement 1)
    posts = []
    for row in rows:
        posts.append(
            {
                "platform": row["platform"],
                "post_id": row["post_id"],
                "author": row["author"],
                "content": row["content"],
                "timestamp": row["timestamp"],
                "post_url": row["post_url"],
                "media": json.loads(row["media"] or "[]"),  # JSON text -> list
            }
        )
    return posts


def get_authors():
    """All different author names, A-Z, for the author dropdown."""
    conn = _connect()
    rows = conn.execute("SELECT DISTINCT author FROM posts ORDER BY author").fetchall()
    conn.close()
    return [row["author"] for row in rows]
