import json
import urllib.request
from datetime import datetime, timezone

# 5 регионов сайта XB Price
REGIONS = {
    "PL": {"currency": "PLN", "market": "PL", "lang": "pl-PL"},
    "TR": {"currency": "TRY", "market": "TR", "lang": "tr-TR"},
    "UA": {"currency": "UAH", "market": "UA", "lang": "uk-UA"},
    "KR": {"currency": "KRW", "market": "KR", "lang": "ko-KR"},
    "JP": {"currency": "JPY", "market": "JP", "lang": "ja-JP"},
}

# Список игр (ID берётся из конца ссылки игры на xbox.com)
GAMES = [
    {"id": "BX3M8L83BBRW", "name": "Cyberpunk 2077"},
    {"id": "9NNX1VVR3KNQ", "name": "Forza Horizon 5"},
    {"id": "9NBLGGH537C2", "name": "Elden Ring"},
]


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
                print(f"Товар не найден: {product_id} ({market})")
                return None

            best_offer = None

            # Перебираем все SKU и все варианты доступности
            for sku_block in products[0].get("DisplaySkuAvailabilities", []):
                for av in sku_block.get("Availabilities", []):
                    actions = av.get("Actions", [])
                    price_info = av.get("OrderManagementData", {}).get("Price", {})
                    list_price = price_info.get("ListPrice", 0) or 0
                    msrp = price_info.get("MSRP", 0) or 0
                    currency = price_info.get("CurrencyCode", "")

                    # Ищем именно вариант покупки с ценой > 0
                    if "Purchase" in actions and list_price > 0:
                        offer = {
                            "price": list_price,
                            "msrp": msrp if msrp > 0 else list_price,
                            "currency": currency,
                        }
                        # Если предложений несколько, берём самую выгодную цену
                        if best_offer is None or offer["price"] < best_offer["price"]:
                            best_offer = offer

            if best_offer:
                print(f"OK {product_id} ({market}): {best_offer['price']} {best_offer['currency']}")
            else:
                print(f"Нет цены покупки для {product_id} ({market})")

            return best_offer
    except Exception as e:
        print(f"Ошибка для {product_id} ({market}): {e}")
        return None


def main():
    result = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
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

    print("Файл prices.json успешно обновлён:", result["updated_at"])


if __name__ == "__main__":
    main()
