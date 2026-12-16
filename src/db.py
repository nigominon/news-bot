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

def get_unnotified(limit: int = 5) -> list[dict]:
    """未通知の記事を新しい順に取り出す"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, title, url FROM articles WHERE notified = 0 "
        "ORDER BY published DESC, id ASC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1], "url": r[2]} for r in rows]


def mark_notified(article_id: int) -> None:
    """通知済みにする"""
    conn = get_connection()
    with conn:
        conn.execute("UPDATE articles SET notified = 1 WHERE id = ?", (article_id,))
    conn.close()