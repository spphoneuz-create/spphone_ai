"""
USD -> UZS (so'm) kursini internetdan olib turadi.
Internet bo'lmasa yoki xato bo'lsa, taxminiy kursga (fallback) tushib qoladi.
Har safar internetga chiqmaslik uchun 6 soatga keshlab qo'yadi.
"""
import time
import requests

FALLBACK_RATE = 12000  # internet bo'lmasa ishlatiladigan taxminiy kurs
CACHE_SECONDS = 6 * 60 * 60  # 6 soat

_cache = {"rate": None, "time": 0}


def get_usd_to_uzs_rate() -> float:
    now = time.time()
    if _cache["rate"] and (now - _cache["time"]) < CACHE_SECONDS:
        return _cache["rate"]

    try:
        resp = requests.get("https://open.er-api.com/v6/latest/USD", timeout=10)
        resp.raise_for_status()
        rate = resp.json()["rates"]["UZS"]
        _cache["rate"] = rate
        _cache["time"] = now
        return rate
    except Exception:
        return _cache["rate"] or FALLBACK_RATE


def usd_to_som(usd_amount: float, round_to: int = 1000) -> int:
    """Dollarni so'mga aylantiradi va chiroyli ko'rinishi uchun yaxlitlaydi (masalan 1000 so'mgacha)."""
    rate = get_usd_to_uzs_rate()
    som = usd_amount * rate
    return int(round(som / round_to) * round_to)


def format_som(amount: int) -> str:
    """277000 -> '277 000'"""
    return f"{amount:,}".replace(",", " ")


if __name__ == "__main__":
    rate = get_usd_to_uzs_rate()
    print(f"Joriy kurs: 1 USD = {rate:.2f} so'm")
    for usd in [23.68, 5, 170.8, 0.99]:
        som = usd_to_som(usd)
        print(f"${usd} -> {format_som(som)} so'm")
