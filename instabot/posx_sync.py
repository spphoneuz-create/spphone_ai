"""
POSX (spp.smap.uz) tizimidan mahsulotlar ro'yxatini avtomatik yangilab turish.

MUHIM: Bu fayl HALI TO'LIQ TAYYOR EMAS - login formasining aniq maydon
nomlarini (masalan "login" yoki "username", "password" yoki "parol")
brauzer orqali tekshirish kerak. Buni qanday topish mumkin:

1. Chrome/Edge'da spp.smap.uz ni oching
2. F12 tugmasini bosing (Developer Tools ochiladi)
3. "Network" bo'limiga o'ting
4. Login qiling (Abduraxmon / 5588 bilan)
5. Ro'yxatda paydo bo'lgan so'rovni (odatda "userController/..." yoki
   shunga o'xshash) bosing va "Payload" yoki "Form Data" qismida qanday
   nom bilan yuborilganini ko'ring (masalan login=Abduraxmon&password=5588)
6. Shu nomlarni pastdagi LOGIN_FIELD_NAME va PASSWORD_FIELD_NAME'ga qo'ying

Buni topib bo'lgach, bu skript har kuni (yoki xohlagan vaqt oralig'ida)
avtomatik ishlab, eng yangi mahsulot ro'yxatini yuklab, data/products.csv
faylini yangilab turadi - qo'lda export qilish shart bo'lmaydi.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://spp.smap.uz"
LOGIN_URL = f"{BASE_URL}/userController/login"  # TODO: haqiqiy manzilni tekshirish kerak
EXPORT_URL = f"{BASE_URL}/some/export/endpoint"  # TODO: "Excel" tugmasi qaysi manzilga so'rov yuborishini aniqlash kerak

LOGIN_FIELD_NAME = "login"        # TODO: brauzerdan tekshirib to'g'rilash
PASSWORD_FIELD_NAME = "password"  # TODO: brauzerdan tekshirib to'g'rilash


def sync_products(save_path="data/products.csv"):
    session = requests.Session()

    login_resp = session.post(LOGIN_URL, data={
        LOGIN_FIELD_NAME: os.environ["POSX_LOGIN"],
        PASSWORD_FIELD_NAME: os.environ["POSX_PASSWORD"],
    })
    login_resp.raise_for_status()

    export_resp = session.get(EXPORT_URL)
    export_resp.raise_for_status()

    with open(save_path, "wb") as f:
        f.write(export_resp.content)

    print(f"Yangilandi: {save_path}")


if __name__ == "__main__":
    sync_products()
