# src/fetch.py
import feedparser
from urllib.parse import urlsplit

def normalize_url(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}{parts.path}"

def fetch_articles(feed_url: str) -> list[dict]:
    feed = feedparser.parse(feed_url)
    return [
        {"title": e.title, "link": e.link, "published": e.get("published", "")}
        for e in feed.entries
    ]

if __name__ == "__main__":
    for a in fetch_articles("http://feeds.bbci.co.uk/news/rss.xml"):  # 実際のRSSに差し替え
        print(a["title"], a["link"])