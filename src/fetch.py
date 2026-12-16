# src/fetch.py
from datetime import datetime, timezone

import feedparser


def fetch_articles(feed_url: str) -> list[dict]:
    feed = feedparser.parse(feed_url)
    articles = []
    for e in feed.entries:
        parsed = e.get("published_parsed")
        published = (
            datetime(*parsed[:6], tzinfo=timezone.utc).isoformat() if parsed else ""
        )
        articles.append({"title": e.title, "link": e.link, "published": published})
    return articles


if __name__ == "__main__":
    for a in fetch_articles("https://www3.nhk.or.jp/rss/news/cat0.xml"):
        print(a["published"], a["title"], a["link"])