# src/notify.py
import os
import requests
from dotenv import load_dotenv

load_dotenv()


def send_slack(text: str) -> None:
    url = os.environ["SLACK_WEBHOOK_URL"]
    res = requests.post(url, json={"text": text}, timeout=10)
    res.raise_for_status()