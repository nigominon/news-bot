# src/main.py
from fetch import fetch_articles
from db import save_articles

FEED_URL = "http://feeds.bbci.co.uk/news/rss.xml"


def main() -> None:
    articles = fetch_articles(FEED_URL)
    # ニュース記事以外(iPlayerや "Download now" など)を除外
    articles = [a for a in articles if "/news/articles/" in a["link"]
                or "/sport/" in a["link"]]
    saved = save_articles(articles)
    print(f"取得: {len(articles)}件 / 新規保存: {saved}件")


if __name__ == "__main__":
    main()