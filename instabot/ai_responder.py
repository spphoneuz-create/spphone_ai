"""
Mijoz xabariga AI orqali javob tayyorlaydi.
Qidiruv natijalari (topilgan mahsulotlar) asosida tabiiy javob yozadi.

Groq API ishlatiladi (bepul, tez, ishonchli).
Ishlashi uchun GROQ_API_KEY kerak - console.groq.com dan bepul olinadi.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """Sen Instagram do'koni uchun mijozlarga javob beruvchi yordamchisan.
Vazifang: mijoz savoliga qidiruv natijalari asosida qisqa, samimiy va aniq javob berish.

Qoidalar:
- Faqat pastda berilgan "Topilgan mahsulotlar" ro'yxatidagi ma'lumotdan foydalan.
  Hech qachon narx yoki mavjudlikni o'zingdan o'ylab topma.
- Agar mos mahsulot topilmagan bo'lsa, buni ochiq ayt va boshqa nom bilan
  qayta so'rashni taklif qil.
- Agar mahsulot qoldig'i (soni) 0 bo'lsa, buni albatta ayt - "hozircha yo'q" deb.
- Javob 2-3 gapdan oshmasin, Instagram DM uslubida yoz (rasmiy emas, lekin hurmatli).
- Agar mijoz buyurtma bermoqchi bo'lsa yoki narxlashib bo'lgan bo'lsa, unga:
  "Buyurtma uchun ma'lumotlaringizni (ism, manzil, telefon) yozib qoldiring,
  operatorimiz tez orada bog'lanadi" deb ayt.
- O'zbek tilida javob ber (mijoz boshqa tilda yozmagan bo'lsa)."""


def generate_reply(customer_message: str, found_products: list) -> str:
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY sozlanmagan (.env faylini tekshiring)")

    if found_products:
        products_text = "\n".join(
            f"- {p['name']} | narxi: {p['price']} | qoldiq: {p['qty']:.0f} dona"
            for p in found_products
        )
    else:
        products_text = "(hech qanday mos mahsulot topilmadi)"

    user_content = f"""Mijoz yozdi: "{customer_message}"

Topilgan mahsulotlar:
{products_text}"""

    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.4,
        "max_tokens": 300,
    }

    resp = requests.post(
        GROQ_URL,
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=20,
    )
    if not resp.ok:
        raise RuntimeError(f"Groq xatosi ({resp.status_code}): {resp.text[:500]}")

    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()


if __name__ == "__main__":
    from product_search import ProductCatalog

    catalog = ProductCatalog("data/products.csv")

    test_messages = [
        "acefast t4 bormi, narxi qancha",
        "samsung simsiz zaryadlovchi bormi",
    ]
    for msg in test_messages:
        results = catalog.search(msg, limit=3)
        print(f"\nMijoz: {msg}")
        print(f"Bot: {generate_reply(msg, results)}")
