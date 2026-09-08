"""
ASOSIY SERVER - Railway'da shu fayl ishga tushiriladi.

Bu bitta dastur ichida uchtasini birlashtiradi:
1. Instagram webhook (mijozlar Instagram DM yozganda shu yerga keladi)
2. Veb-panel (buyurtmalarni ko'rish - http://.../ )
3. Telegram sinov boti (fon rejimida, ixtiyoriy)

Ishlatish (Railway'da): python3 server.py
Ishlatish (kompyuteringizda sinash uchun ham xuddi shunday ishlaydi)
"""
import os
import time
import threading

import requests
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

from bot_core import handle_message
from orders_db import list_orders, update_order_status, get_stats
from instagram_client import send_instagram_message

load_dotenv()

app = Flask(__name__)

VERIFY_TOKEN = os.environ.get("INSTAGRAM_VERIFY_TOKEN", "sp_phone_verify_2026")


# ============ INSTAGRAM WEBHOOK ============

@app.route("/webhook", methods=["GET"])
def webhook_verify():
    """Meta bu manzilni tasdiqlash uchun bir marta chaqiradi."""
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Tasdiqlash muvaffaqiyatsiz", 403


@app.route("/webhook", methods=["POST"])
def webhook_receive():
    """Instagram'dan kelgan har bir yangi DM shu yerga tushadi."""
    data = request.get_json(force=True, silent=True) or {}
    for entry in data.get("entry", []):
        for event in entry.get("messaging", []):
            message = event.get("message", {})
            sender_id = event.get("sender", {}).get("id")
            text = message.get("text")

            # o'zimiz yuborgan xabarlarni ("echo") e'tiborsiz qoldiramiz
            if not sender_id or not text or message.get("is_echo"):
                continue

            reply = handle_message(sender_id, sender_id, text)
            try:
                send_instagram_message(sender_id, reply)
            except Exception as e:
                print(f"[XATO] Instagram'ga yuborilmadi: {e}")

    return jsonify({"status": "ok"}), 200


# ============ VEB-PANEL (buyurtmalar) ============

@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/orders")
def api_orders():
    return jsonify({"orders": list_orders(limit=200), "stats": get_stats()})


@app.route("/api/orders/<int:order_id>/status", methods=["POST"])
def api_update_status(order_id):
    status = request.json.get("status")
    if status not in ("yangi", "tasdiqlandi", "yetkazildi", "bekor qilindi"):
        return jsonify({"error": "noto'g'ri status"}), 400
    update_order_status(order_id, status)
    return jsonify({"ok": True})


# ============ TELEGRAM (fon rejimida, ixtiyoriy sinov kanali) ============

def telegram_polling_loop():
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        print("TELEGRAM_BOT_TOKEN yo'q - Telegram kanali o'chirilgan.")
        return

    api_url = f"https://api.telegram.org/bot{bot_token}"
    last_update_id = None
    print("Telegram sinov kanali fon rejimida ishga tushdi.")

    while True:
        try:
            params = {"timeout": 30}
            if last_update_id:
                params["offset"] = last_update_id
            resp = requests.get(f"{api_url}/getUpdates", params=params, timeout=35)
            updates = resp.json().get("result", [])
            for update in updates:
                last_update_id = update["update_id"] + 1
                message = update.get("message")
                if not message or "text" not in message:
                    continue
                chat_id = str(message["chat"]["id"])
                username = message["from"].get("username") or message["from"].get("first_name", "")
                text = message["text"]
                reply = handle_message(chat_id, username, text)
                requests.post(f"{api_url}/sendMessage", json={"chat_id": chat_id, "text": reply})
        except Exception as e:
            print(f"[XATO] Telegram polling: {e}")
            time.sleep(5)


threading.Thread(target=telegram_polling_loop, daemon=True).start()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Server ishga tushdi: port {port}")
    app.run(host="0.0.0.0", port=port)
