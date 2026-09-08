"""
Mijozga aniq shablon bo'yicha javob tayyorlaydi (narx so'mda, chiroyli formatda).
Mahsulot topilganda AI o'rniga shu qat'iy shablon ishlatiladi - shunda javob
har doim bir xil, tartibli ko'rinishda chiqadi.
"""
from currency import usd_to_som, format_som

ORDER_CALL_TO_ACTION = (
    "\n📝 Buyurtma berish uchun ismingiz, manzilingiz va telefon raqamingizni "
    "yozib qoldiring, operatorimiz tez orada bog'lanadi 📞"
)


MARKUP = 1.40  # narx ustiga 40% qo'shiladi


def format_products_reply(products: list) -> str:
    """Topilgan mahsulot(lar) uchun qat'iy shablon bo'yicha, emojili chiroyli javob tuzadi."""
    blocks = []
    for p in products:
        marked_up_price = p["price"] * MARKUP
        som = usd_to_som(marked_up_price)
        qty = p["qty"]
        stock_emoji = "✅" if qty > 0 else "❌"
        blocks.append(
            f"🛍️ Tovar nomi: {p['name']};\n"
            f"💰 Narxi: {format_som(som)} so'm;\n"
            f"{stock_emoji} Do'konimizda: {qty:.0f} ta;"
        )
    return "\n\n".join(blocks) + "\n" + ORDER_CALL_TO_ACTION


def product_summary_lines(products: list) -> str:
    """
    Buyurtma bazasida saqlash uchun - mahsulot nomi, narxi (so'mda, ustama bilan)
    va qoldig'ini qisqa qatorlarda tayyorlaydi. Veb-panelda shu ko'rinishda chiqadi.
    """
    lines = []
    for p in products:
        marked_up_price = p["price"] * MARKUP
        som = usd_to_som(marked_up_price)
        lines.append(f"{p['name']} — {format_som(som)} so'm ({p['qty']:.0f} ta qoldi)")
    return "\n".join(lines)


if __name__ == "__main__":
    from product_search import ProductCatalog

    catalog = ProductCatalog("data/products.csv")
    results = catalog.search("acefast t4", limit=1)
    print(format_products_reply(results))
