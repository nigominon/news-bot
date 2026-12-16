# src/db.py
import hashlib
import json
import os
from urllib.parse import urlsplit

import firebase_admin
from firebase_admin import credentials, firestore
from google.api_core.exceptions import AlreadyExists
from google.cloud.firestore_v1.base_query import FieldFilter

_db = None


def normalize_url(url: str) -> str:
    """?以降(計測用パラメータ)を除いたURLにする"""
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}{parts.path}"


def get_db():
    """Firestoreに接続する。GitHub Actionsでは環境変数、ローカルではJSONファイルを使う"""
    global _db
    if _db is None:
        raw = os.environ.get("FIREBASE_SERVICE_ACCOUNT")
        if raw:
            cred = credentials.Certificate(json.loads(raw))
        else:
            cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
        _db = firestore.client()
    return _db


def _articles():
    return get_db().collection("articles")


def _doc_id(url: str) -> str:
    # URLには "/" が含まれ、ドキュメントIDに使えないためハッシュ化する
    return hashlib.sha256(url.encode()).hexdigest()


def save_articles(articles: list[dict]) -> int:
    """新しい記事だけ保存し、保存できた件数を返す"""
    saved = 0
    for a in articles:
        url = normalize_url(a["link"])
        try:
            # create() は、同じIDがすでにあると失敗する = 重複排除になる
            _articles().document(_doc_id(url)).create(
                {
                    "title": a["title"],
                    "url": url,
                    "published": a["published"],
                    "notified": False,
                    "created_at": firestore.SERVER_TIMESTAMP,
                }
            )
            saved += 1
        except AlreadyExists:
            pass
    return saved


def get_unnotified(limit: int = 5) -> list[dict]:
    """未通知の記事を、公開日時の新しい順に取り出す"""
    docs = _articles().where(filter=FieldFilter("notified", "==", False)).stream()
    items = [{"id": d.id, **d.to_dict()} for d in docs]
    items.sort(key=lambda x: x["published"], reverse=True)
    return items[:limit]


def mark_notified(article_id: str) -> None:
    _articles().document(article_id).update({"notified": True})


def mark_all_notified() -> None:
    """残りの未通知記事も通知済みにする(古い記事を後日送らないため)"""
    docs = _articles().where(filter=FieldFilter("notified", "==", False)).stream()
    batch = get_db().batch()
    for d in docs:
        batch.update(d.reference, {"notified": True})
    batch.commit()