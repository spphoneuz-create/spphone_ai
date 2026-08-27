# Instagram AI-bot — Do'kon uchun avtomatik javob beruvchi

## Bu nima?
Instagram DM'ga yozgan mijozlarga, 16 000+ mahsulot ro'yxati asosida,
avtomatik va tabiiy javob beradigan bot. Buyurtma bermoqchi bo'lgan
mijozlar haqidagi ma'lumot Telegram'ga yuboriladi.

## Fayllar tuzilishi
- `product_search.py` — 16000+ mahsulot orasidan qidiruv (tez, xatoga chidamli)
- `ai_responder.py` — Claude AI orqali tabiiy javob yozish
- `telegram_notify.py` — buyurtmalarni Telegram'ga yuborish
- `posx_sync.py` — POSX tizimidan mahsulotlarni avtomatik yangilab turish (hali sozlanishi kerak — faylning ichidagi izohga qarang)
- `main.py` — hammasini birlashtiruvchi asosiy fayl (hozircha sinov rejimida)
- `data/products.csv` — mahsulotlar ro'yxati (sen yuborgan fayldan olingan)
- `.env` — barcha maxfiy kalitlar (parollar, tokenlar) shu yerda

## Hozirgi holat — nima ishlaydi, nima kutilmoqda

| Qism | Holat |
|---|---|
| Mahsulot qidirish (16000 ta orasidan) | ✅ Tayyor va sinovdan o'tgan |
| AI javob yozish | ✅ Kod tayyor — Anthropic API kaliti kerak |
| Telegram'ga buyurtma yuborish | ✅ Kod tayyor — Telegram token bor, Chat ID kerak |
| POSX'dan avtomatik yangilanish | ⏳ Login formasi tekshirilishi kerak (faylda yo'riqnoma bor) |
| Instagram bilan bog'lanish | ⏳ Meta App Review kutilmoqda |

## Keyingi qadamlar (sening tomondan)

1. **ANTHROPIC_API_KEY olish** — console.anthropic.com saytida ro'yxatdan
   o'tib, API kalit yaratish kerak (pullik, lekin har bir xabar juda arzon —
   taxminan 1000 xabarga $1-3 atrofida). Shu kalitni `.env` fayliga qo'yasan.

2. **Telegram Chat ID topish** — botga birinchi xabarni yuborganingdan keyin
   menga ayt, men senga Chat ID'ni qanday topishni ko'rsataman.

3. **POSX login formasini tekshirish** — `posx_sync.py` faylidagi
   yo'riqnomaga qarab, brauzer orqali aniq maydon nomlarini top (yoki
   menga login qilganingda ochilgan sahifa/so'rovning skrinshotini tashla,
   men ko'rib beraman).

4. **Hosting tanlash** — bot 24/7 ishlashi uchun serverda turishi kerak.
   Tavsiya: Railway.app yoki Render.com — GitHub'ga kodni yuklab, ularga
   ulaysan, bir necha marta bosish bilan ishga tushadi (haqiqiy dasturlash
   shart emas). Buni birga qilamiz, qachon tayyor bo'lsang ayt.

## Sinab ko'rish (hozir, kompyuteringda)

Agar kimdir (dasturchi tanish) yordam bera olsa, sinash uchun:

```
cd instabot
pip install -r requirements.txt
python3 product_search.py      # qidiruvni sinaydi (internetsiz ishlaydi)
python3 main.py                 # to'liq suhbatni sinaydi (ANTHROPIC_API_KEY kerak)
```
