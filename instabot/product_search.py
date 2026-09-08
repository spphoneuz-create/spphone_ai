"""
Mahsulotlarni qidirish moduli.
16000+ tovar orasidan mijoz yozgan matnga eng mos keladiganlarini tez topadi.
Tashqi kutubxona shart emas - faqat Python standart vositalari.

Tezlik uchun: teskari indeks (inverted index) - har bir so'z qaysi
mahsulotlarda uchrashini oldindan hisoblab qo'yamiz, shunda qidiruvda
16000 tani emas, faqat mos nomzodlarni tekshiramiz.
"""
import csv
import re
from difflib import SequenceMatcher
from collections import defaultdict


# Mijozlar savolida tez-tez ishlatadigan, lekin mahsulotni aniqlamaydigan so'zlar.
# Bularni hisobga olmasak, qidiruv aniqroq ishlaydi.
STOPWORDS = {
    "BORMI", "BOR", "BORMIKAN", "NARXI", "NARX", "QANCHA", "QANCHADAN",
    "KERAK", "SOTIB", "OLMOQCHIMAN", "OLAMAN", "BOLADIMI", "BO", "MAVJUDMI",
    "MAVJUD", "QOLDIQ", "QOLDIMI", "BERING", "AYTING", "ASSALOMU", "ALEYKUM",
    "SALOM", "ILTIMOS", "RASM", "TASHLANG", "YUBORING", "QANAQA", "QANDAY",
    "NECHA", "NECHAGA", "PULI", "SUMMASI", "BAHOSI", "BAHO", "SHU", "BU",
    "MENGA", "UCHUN", "VA", "YOKI", "HAM", "MI", "DA", "GA",
}


def _normalize(text: str, drop_stopwords: bool = False):
    text = text.upper()
    text = re.sub(r"[^A-ZА-Я0-9\s]", " ", text)
    tokens = text.split()
    if drop_stopwords:
        filtered = [t for t in tokens if t not in STOPWORDS]
        return filtered if filtered else tokens  # hammasi stopword bo'lsa, asl holicha qoldiramiz
    return tokens


class ProductCatalog:
    def __init__(self, csv_path: str):
        self.products = []
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # header: Продукт ID, Продукт, Итого, цена
            for row in reader:
                if len(row) < 4:
                    continue
                try:
                    name = row[1]
                    self.products.append({
                        "id": row[0],
                        "name": name,
                        "qty": float(row[2]) if row[2] else 0,
                        "price": float(row[3]) if row[3] else 0,
                        "tokens": set(_normalize(name)),
                    })
                except ValueError:
                    continue

        # Teskari indeks: {so'z: [mahsulot indekslari]}
        self._index = defaultdict(set)
        for i, p in enumerate(self.products):
            for tok in p["tokens"]:
                self._index[tok].add(i)
        self._vocab = list(self._index.keys())

    def _closest_vocab_tokens(self, qt, top=3, threshold=0.8):
        scored = []
        for vt in self._vocab:
            if vt[:1] != qt[:1]:  # tezlik uchun: bir xil harf bilan boshlanadiganlarni solishtiramiz
                continue
            r = SequenceMatcher(None, qt, vt).ratio()
            if r >= threshold:
                scored.append((r, vt))
        scored.sort(key=lambda x: -x[0])
        return [vt for _, vt in scored[:top]]

    def _score(self, query_tokens, accepted_forms, product):
        """accepted_forms: {so'rov so'zi -> shu so'zga mos deb topilgan shakllar to'plami}"""
        p_tokens = product["tokens"]
        hits = sum(
            1 for qt in query_tokens if accepted_forms[qt] & p_tokens
        )
        overlap_score = hits / len(query_tokens)
        whole_score = SequenceMatcher(
            None, " ".join(query_tokens), " ".join(sorted(p_tokens))
        ).ratio()
        return 100 * (0.75 * overlap_score + 0.25 * whole_score)

    def search(self, query: str, limit: int = 5, min_score: int = 45, relative_margin: float = 15):
        """
        relative_margin: eng yuqori ball bilan solishtirganda shuncha balldan
        ko'p farq qiladigan natijalar chiqarib tashlanadi (aloqasiz mahsulotlar
        ro'yxatga tushib qolmasligi uchun).
        """
        query_tokens = _normalize(query, drop_stopwords=True)
        if not query_tokens:
            return []

        # 1-bosqich: har bir so'rov so'zi uchun qaysi haqiqiy so'zlarga mos
        # kelishini aniqlaymiz (aniq mos yoki imlo xatosiga chidamli mos)
        accepted_forms = {}
        candidate_ids = set()
        for qt in query_tokens:
            if qt in self._index:
                forms = {qt}
            else:
                forms = set(self._closest_vocab_tokens(qt))
            accepted_forms[qt] = forms
            for form in forms:
                candidate_ids |= self._index[form]

        # 2-bosqich: faqat nomzodlarni aniq ballash (endi fuzzy moslikni ham hisobga olib)
        scored = []
        for i in candidate_ids:
            s = self._score(query_tokens, accepted_forms, self.products[i])
            if s >= min_score:
                scored.append((s, self.products[i]))
        scored.sort(key=lambda x: -x[0])

        if not scored:
            return []

        # 3-bosqich: faqat eng yaxshi natijaga yaqin bo'lganlarni qoldiramiz -
        # shu bilan mutlaqo boshqa modellar ro'yxatga aralashib qolmaydi
        top_score = scored[0][0]
        filtered = [(s, p) for s, p in scored if s >= top_score - relative_margin]

        return [{**p, "score": s} for s, p in filtered[:limit]]

    def get_by_id(self, product_id: str):
        for p in self.products:
            if p["id"] == str(product_id):
                return p
        return None


if __name__ == "__main__":
    import time
    t0 = time.time()
    catalog = ProductCatalog("data/products.csv")
    print(f"Jami mahsulotlar: {len(catalog.products)} | yuklash vaqti: {time.time()-t0:.2f}s")

    test_queries = [
        "acefast t4 bormi",
        "fen hoco hp11",
        "holder e10 narxi qancha",
        "aceefast d3 kolonka",
        "blu acefast t6",
        "samsung simsiz zaryadlovchi",
    ]
    for q in test_queries:
        t0 = time.time()
        results = catalog.search(q, limit=3)
        dt = time.time() - t0
        print(f"\nSo'rov: '{q}'  ({dt*1000:.0f} ms)")
        if not results:
            print("  -> hech narsa topilmadi")
        for r in results:
            print(f"  -> {r['name']} | narx: {r['price']} | qoldiq: {r['qty']} | mos: {r['score']:.0f}%")
