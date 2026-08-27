"""
Botning asosiy fayli. Hozircha: Instagram xabarini simulyatsiya qilib,
to'liq oqimni sinab ko'rish uchun (qidiruv -> AI javob -> kerak bo'lsa Telegram).

Instagram webhook qismi keyingi bosqichda shu yerga ulanadi
(Meta App Review o'tgandan keyin).
"""
from product_search import ProductCatalog
from ai_responder import generate_reply
from telegram_notify import send_order_to_telegram

catalog = ProductCatalog("data/products.csv")

# Har bir mijoz bilan suhbatni vaqtincha xotirada saqlaymiz (MVP uchun yetarli;
# keyinchalik buni baza - masalan SQLite - ga ko'chiramiz)
conversations = {}

ORDER_KEYWORDS = ["buyurtma", "olaman", "yetkazib", "xarid qilaman", "sotib olaman"]


def handle_message(instagram_username: str, message_text: str) -> str:
    history = conversations.setdefault(instagram_username, [])
    history.append(f"Mijoz: {message_text}")

    results = catalog.search(message_text, limit=3)
    reply = generate_reply(message_text, results)
    history.append(f"Bot: {reply}")

    # Agar mijoz buyurtma niyatini bildirsa - Telegram'ga xabar yuboramiz
    if any(kw in message_text.lower() for kw in ORDER_KEYWORDS):
        summary = "\n".join(history[-6:])  # oxirgi bir necha xabar
        send_order_to_telegram(instagram_username, summary)

    return reply


if __name__ == "__main__":
    print("=== Sinov rejimi: Instagram xabarini qo'lda kiriting ===")
    print("(chiqish uchun 'exit' yozing)\n")
    username = "sinov_mijoz"
    while True:
        msg = input("Mijoz: ")
        if msg.strip().lower() == "exit":
            break
        reply = handle_message(username, msg)
        print(f"Bot: {reply}\n")
