"""
Mijoz buyurtmalarini (ism, telefon, manzil) doimiy saqlaydigan baza.
SQLite ishlatiladi - alohida dastur o'rnatish shart emas, hammasi
"orders.db" nomli bitta faylda saqlanadi.
"""
import sqlite3
from datetime import datetime

DB_PATH = "orders.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            chat_id TEXT NOT NULL,
            username TEXT,
            product_context TEXT,
            raw_message TEXT NOT NULL,
            status TEXT DEFAULT 'yangi'
        )
    """)
    conn.commit()
    conn.close()


def save_order(chat_id: str, username: str, raw_message: str, product_context: str = "") -> int:
    """Buyurtmani bazaga yozadi va uning ID raqamini qaytaradi."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.execute(
        "INSERT INTO orders (created_at, chat_id, username, product_context, raw_message) "
        "VALUES (?, ?, ?, ?, ?)",
        (datetime.now().isoformat(timespec="seconds"), str(chat_id), username or "",
         product_context, raw_message),
    )
    order_id = cur.lastrowid
    conn.commit()
    conn.close()
    return order_id


def update_order_status(order_id: int, status: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    conn.commit()
    conn.close()


def get_stats():
    conn = sqlite3.connect(DB_PATH)
    total = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    new = conn.execute("SELECT COUNT(*) FROM orders WHERE status = 'yangi'").fetchone()[0]
    today = conn.execute(
        "SELECT COUNT(*) FROM orders WHERE date(created_at) = date('now', 'localtime')"
    ).fetchone()[0]
    conn.close()
    return {"total": total, "new": new, "today": today}


def list_orders(limit: int = 50):
    """Oxirgi buyurtmalarni ko'rish uchun (masalan tekshirish uchun)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    init_db()
    orders = list_orders()
    if not orders:
        print("Hali buyurtmalar yo'q.")
    else:
        for o in orders:
            print(f"#{o['id']} | {o['created_at']} | {o['username']} | {o['raw_message'][:60]}")
