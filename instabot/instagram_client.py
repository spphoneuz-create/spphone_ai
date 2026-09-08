"""
Instagram'ga xabar yuborish uchun.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN")
API_VERSION = "v21.0"


def send_instagram_message(recipient_id: str, text: str):
    if not ACCESS_TOKEN:
        raise RuntimeError("INSTAGRAM_ACCESS_TOKEN sozlanmagan (.env faylini tekshiring)")

    url = f"https://graph.instagram.com/{API_VERSION}/me/messages"
    resp = requests.post(
        url,
        params={"access_token": ACCESS_TOKEN},
        json={"recipient": {"id": recipient_id}, "message": {"text": text}},
        timeout=15,
    )
    if not resp.ok:
        raise RuntimeError(f"Instagram xatosi ({resp.status_code}): {resp.text[:400]}")
    return resp.json()
