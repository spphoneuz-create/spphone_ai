"""
Buyurtmalarni Telegram'ga yuboradi.
TELEGRAM_BOT_TOKEN va TELEGRAM_CHAT_ID muhit o'zgaruvchilaridan olinadi.
"""
import os
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")


def send_order_to_telegram(instagram_username: str, conversation_summary: str):
    """Yangi buyurtma haqida Telegram'ga xabar yuboradi."""
    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN yoki TELEGRAM_CHAT_ID sozlanmagan (.env faylini tekshiring)"
        )

    text = (
        f"🛒 *Yangi buyurtma / mijoz*\n"
        f"Instagram: @{instagram_username}\n\n"
        f"{conversation_summary}"
    )
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    # E'tibor: buni ishga tushirish uchun internet aloqasi va to'g'ri
    # TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID kerak.
    send_order_to_telegram(
        instagram_username="test_mijoz",
        conversation_summary="Mahsulot: BLU ACEFAST T4\nNarxi: 23.68$\nMijoz buyurtma bermoqchi.",
    )
    print("Yuborildi!")
