import json
import urllib.request
from datetime import datetime, timezone

# Регионы для прямого запроса цен в Xbox Store
# (UA не опрашивается напрямую, т.к. прямых цен в гривне нет — пересчитываем через rates)
REGIONS = {
    "PL": {"currency": "PLN", "market": "PL", "lang": "pl-PL"},
    "TR": {"currency": "TRY", "market": "TR", "lang": "tr-TR"},
    "KR": {"currency": "KRW", "market": "KR", "lang": "ko-KR"},
    "JP": {"currency": "JPY", "market": "JP", "lang": "ja-JP"},
}

# Проверенные 12-символьные ID игр из ссылок на xbox.com
GAMES = [
    {"id": "BX3M8L83BBRW", "name": "Cyberpunk 2077"},
    {"id": "9P3J32CTXLRZ", "name": "ELDEN RING"},
    {"id": "9NKX70BBCDRN", "name": "Forza Horizon 5 (Standard)"},
]

# Валюты для пересчёта цен на сайте (курс к 1 USD)
RATE_CURRENCIES = ["USD", "EUR", "PLN", "TRY", "UAH", "KRW", "JPY"]


def fetch_exchange_rates():
    url = "https://open.er-api.com/v6/latest/USD"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            all_rates = data.get("rates", {})
            rates = {
                code: round(float(all_rates[code]), 4)
                for code in RATE_CURRENCIES
                if code in all_rates
            }
            if rates:
                print(f"OK курсы валют (к 1 USD): {rates}")
                return {"base": "USD", "values": rates}
            print("Курсы валют не найдены в ответе API")
            return None
    except Exception as e:
        print(f"Ошибка загрузки курсов валют: {e}")
        return None


def fetch_xbox_price(product_id, market, lang):
    url = (
        f"https://displaycatalog.mp.microsoft.com/v7.0/products"
        f"?bigIds={product_id}&market={market}&languages={lang}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            products = data.get("Products") or []
            if not products:
                print(f"Товар не найден: {product_id} ({market})")
                return None

            best_offer = None

            for sku_block in products[0].get("DisplaySkuAvailabilities") or []:
                for av in sku_block.get("Availabilities") or []:
                    actions = av.get("Actions") or []
                    order_data = av.get("OrderManagementData") or {}
                    price_info = order_data.get("Price") or {}
                    list_price = price_info.get("ListPrice", 0) or 0
                    msrp = price_info.get("MSRP", 0) or 0
                    currency = price_info.get("CurrencyCode") or ""

                    # Ищем именно покупку (Purchase) с ценой > 0
                    if "Purchase" in actions and list_price > 0:
                        offer = {
                            "price": list_price,
                            "msrp": msrp if msrp > 0 else list_price,
                            "currency": currency,
                        }
                        if best_offer is None or offer["price"] < best_offer["price"]:
                            best_offer = offer

            if best_offer:
                print(
                    f"OK {product_id} ({market}): "
                    f"{best_offer['price']} / {best_offer['msrp']} {best_offer['currency']}"
                )
            else:
                print(f"Нет цены покупки: {product_id} ({market})")

            return best_offer
    except Exception as e:
        print(f"Ошибка для {product_id} ({market}): {e}")
        return None


def main():
    result = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "rates": fetch_exchange_rates(),
        "games": {},
    }

    for game in GAMES:
        gid = game["id"]
        result["games"][gid] = {"name": game["name"], "prices": {}}
        for code, cfg in REGIONS.items():
            info = fetch_xbox_price(gid, cfg["market"], cfg["lang"])
            if info:
                result["games"][gid]["prices"][code] = info

    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("Файл prices.json обновлён:", result["updated_at"])


if __name__ == "__main__":
    main()
