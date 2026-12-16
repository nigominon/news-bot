# src/db.py
import sqlite3
from urllib.parse import urlsplit

DB_PATH = "articles.db"


def normalize_url(url: str) -> str:
    """?以降(計測用パラメータ)を除いたURLにする"""
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}{parts.path}"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            published TEXT,
            notified INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    return conn


def save_articles(articles: list[dict]) -> int:
    """新しい記事だけ保存し、保存できた件数を返す"""
    conn = get_connection()
    saved = 0
    with conn:
        for a in articles:
            cur = conn.execute(
                "INSERT OR IGNORE INTO articles (title, url, published) VALUES (?, ?, ?)",
                (a["title"], normalize_url(a["link"]), a["published"]),
            )
            saved += cur.rowcount
    conn.close()
    return saved