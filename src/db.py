import sqlite3
from pathlib import Path

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    google_url TEXT PRIMARY KEY,
    keywords   TEXT NOT NULL,
    title      TEXT NOT NULL,
    source     TEXT,
    source_url TEXT,
    published  TEXT NOT NULL,
    url        TEXT,
    content    TEXT,
    status     TEXT NOT NULL DEFAULT 'pending'
);
CREATE TABLE IF NOT EXISTS done_windows (window_key TEXT PRIMARY KEY);
"""


def connect():
    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(config.DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def save_article(con, keyword, item):
    row = con.execute(
        "SELECT keywords FROM articles WHERE google_url = ?", (item["google_url"],)
    ).fetchone()
    if row:
        keywords = row["keywords"].split("; ")
        if keyword not in keywords:
            con.execute(
                "UPDATE articles SET keywords = ? WHERE google_url = ?",
                ("; ".join(keywords + [keyword]), item["google_url"]),
            )
        return
    con.execute(
        "INSERT INTO articles (google_url, keywords, title, source, source_url, published) "
        "VALUES (:google_url, :keyword, :title, :source, :source_url, :published)",
        {**item, "keyword": keyword},
    )
