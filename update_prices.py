import json
import urllib.request
from datetime import datetime, timezone

# 5 регіонів сайту XB Price
REGIONS = {
    "PL": {"currency": "PLN", "market": "PL", "lang": "pl-PL"},
    "TR": {"currency": "TRY", "market": "TR", "lang": "tr-TR"},
    "UA": {"currency": "UAH", "market": "UA", "lang": "uk-UA"},
    "KR": {"currency": "KRW", "market": "KR", "lang": "ko-KR"},
    "JP": {"currency": "JPY", "market": "JP", "lang": "ja-JP"},
}

# Список ігор (12-символьний ID береться з кінця посилання гри на xbox.com)
GAMES = [
    {"id": "BX3M8L83BBRW", "name": "Cyberpunk 2077"},
    {"id": "9NNX1VVR3KNQ", "name": "Forza Horizon 5"},
    {"id": "9NBLGGH537C2", "name": "Elden Ring"},
]

# Валюти для перерахунку цін (курс відносно 1 USD)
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
                print(f"OK курси валют (к 1 USD): {rates}")
                return {"base": "USD", "values": rates}
            print("Курси валют не знайдені у відповіді API")
            return None
    except Exception as e:
        print(f"Помилка завантаження курсів валют: {e}")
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
            products = data.get("Products", [])
            if not products:
                print(f"Товар не знайдено: {product_id} ({market})")
                return None

            product = products[0]
            loc_props = product.get("LocalizedProperties", [])
            api_title = loc_props[0].get("ProductTitle", "?") if loc_props else "?"

            best_offer = None
            debug_samples = []

            for sku_block in product.get("DisplaySkuAvailabilities", []):
                sku_info = sku_block.get("Sku") or {}
                sku_type = sku_info.get("SkuType", "?")
                for av in sku_block.get("Availabilities", []):
                    actions = av.get("Actions", [])
                    order_data = av.get("OrderManagementData") or {}
                    price_info = order_data.get("Price") or {}
                    list_price = price_info.get("ListPrice", 0) or 0
                    msrp = price_info.get("MSRP", 0) or 0
                    currency = price_info.get("CurrencyCode", "")

                    if len(debug_samples) < 6:
                        debug_samples.append(
                            f"sku={sku_type}, actions={actions}, price={list_price} {currency}"
                        )

                    # Шукаємо саме покупку (Purchase) з ціною > 0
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
                    f"OK {product_id} [{api_title}] ({market}): "
                    f"{best_offer['price']} {best_offer['currency']}"
                )
            else:
                print(
                    f"Немає ціни покупки для {product_id} [{api_title}] ({market}). "
                    f"Приклади записів: {debug_samples}"
                )

            return best_offer
    except Exception as e:
        print(f"Помилка для {product_id} ({market}): {e}")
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

    print("Файл prices.json успішно оновлено:", result["updated_at"])


if __name__ == "__main__":
    main()
