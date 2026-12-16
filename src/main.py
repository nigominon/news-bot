# src/main.py
from fetch import fetch_articles
from db import save_articles, get_unnotified, mark_notified
from notify import send_slack
from db import save_articles, get_unnotified, mark_notified, mark_all_notified

FEED_URL = "https://news.web.nhk/n-data/conf/na/rss/cat0.xml"


def main() -> None:
    articles = fetch_articles(FEED_URL)
    saved = save_articles(articles)
    print(f"取得: {len(articles)}件 / 新規保存: {saved}件")

    targets = get_unnotified(limit=5)
    for a in targets:
        send_slack(f"{a['title']}\n{a['url']}")
        mark_notified(a["id"])
    print(f"通知: {len(targets)}件")

    targets = get_unnotified(limit=5)
    for a in targets:
        send_slack(f"{a['title']}\n{a['url']}")
        mark_notified(a["id"])
    mark_all_notified()  # 送らなかった古い分は捨てる
    print(f"通知: {len(targets)}件")


if __name__ == "__main__":
    main()