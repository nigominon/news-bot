# src/main.py
from fetch import fetch_articles
from db import save_articles, get_unnotified, mark_notified
from notify import send_slack

FEED_URL = "http://feeds.bbci.co.uk/news/rss.xml"


def main() -> None:
    articles = fetch_articles(FEED_URL)
    articles = [a for a in articles if "/news/articles/" in a["link"]
                or "/sport/" in a["link"]]
    saved = save_articles(articles)
    print(f"取得: {len(articles)}件 / 新規保存: {saved}件")

    targets = get_unnotified(limit=5)
    for a in targets:
        send_slack(f"{a['title']}\n{a['url']}")
        mark_notified(a["id"])
    print(f"通知: {len(targets)}件")


if __name__ == "__main__":
    main()