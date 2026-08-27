"""
SINOV BOTI: Instagram tayyor bo'lgunga qadar, bot "miyasini"
(mahsulot qidirish + AI javob) to'g'ridan-to'g'ri Telegram orqali sinash uchun.

Ishga tushirilgach, botga (BotFather orqali yaratilgan) Telegram'da
yozgan har bir kishiga xuddi Instagram mijozidek javob beradi.

Ishlatish: python3 telegram_test_bot.py
To'xtatish: Ctrl+C
"""
import os
import time
import requests
from dotenv import load_dotenv

from product_search import ProductCatalog
from ai_responder import generate_reply

load_dotenv()

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

catalog = ProductCatalog("data/products.csv")


def get_updates(offset=None):
    params = {"timeout": 30}
    if offset:
        params["offset"] = offset
    resp = requests.get(f"{API_URL}/getUpdates", params=params, timeout=35)
    resp.raise_for_status()
    return resp.json()["result"]


def send_message(chat_id, text):
    requests.post(f"{API_URL}/sendMessage", json={"chat_id": chat_id, "text": text})


def main():
    print("Sinov boti ishga tushdi. Telegram'da botga yozib ko'ring (Ctrl+C - to'xtatish)...")
    last_update_id = None
    while True:
        updates = get_updates(offset=last_update_id)
        for update in updates:
            last_update_id = update["update_id"] + 1
            message = update.get("message")
            if not message or "text" not in message:
                continue

            chat_id = message["chat"]["id"]
            text = message["text"]
            print(f"Mijoz ({chat_id}): {text}")

            results = catalog.search(text, limit=3)
            reply = generate_reply(text, results)
            print(f"Bot: {reply}\n")
            send_message(chat_id, reply)


if __name__ == "__main__":
    main()
