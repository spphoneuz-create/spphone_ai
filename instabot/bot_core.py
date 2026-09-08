"""
Botning "miyasi" - Instagram va Telegram ikkalasi ham shu yerdagi
bitta mantiqdan foydalanadi, shunda ikki joyda bir xil kod takrorlanmaydi.
"""
import re

from product_search import ProductCatalog
from ai_responder import generate_reply
from reply_formatter import format_products_reply, product_summary_lines
from orders_db import init_db, save_order

catalog = ProductCatalog("data/products.csv")
init_db()

# Mijoz buyurtma ma'lumotini kutayotgan holatni saqlaymiz: {mijoz_id: "mahsulot(lar) matni"}
awaiting_order = {}

PHONE_PATTERN = re.compile(r"(\+?\d[\d\s\-]{7,14}\d)")

WELCOME_TEXT = (
    "👋 Assalomu alaykum! Bizning do'konimizga xush kelibsiz.\n\n"
    "Qidirayotgan mahsulot nomini yozing (masalan: \"acefast t4\" yoki "
    "\"fen hoco hp11\"), men sizga narxi va mavjudligini aytib beraman."
)


def looks_like_order(text: str) -> bool:
    return bool(PHONE_PATTERN.search(text))


def handle_order(customer_id: str, username: str, text: str, product_context: str) -> str:
    order_id = save_order(customer_id, username, text, product_context)
    awaiting_order.pop(customer_id, None)
    return (
        f"✅ Buyurtmangiz qabul qilindi! (№{order_id})\n"
        f"Operatorimiz tez orada siz bilan bog'lanadi 📞"
    )


def handle_message(customer_id: str, username: str, text: str) -> str:
    """
    customer_id: mijozning Telegram chat_id yoki Instagram-scoped user ID.
    Ikkalasi ham shu funksiyani ishlatadi.
    """
    if text.strip().startswith("/start"):
        return WELCOME_TEXT

    if looks_like_order(text):
        product_context = awaiting_order.get(customer_id, "(mahsulot aniq emas)")
        return handle_order(customer_id, username, text, product_context)

    results = catalog.search(text, limit=3)
    if results:
        awaiting_order[customer_id] = product_summary_lines(results)
        return format_products_reply(results)

    return generate_reply(text, results)
