import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
}

GAMES_FILE = "games.json"
PRICES_FILE = "prices.json"
BATCH_SIZE = 20
REQUEST_DELAY = 0.2

REGIONS = [
    ("PL", "PL", "pl-PL", "PLN"),
    ("TR", "TR", "tr-TR", "TRY"),
    ("KR", "KR", "ko-KR", "KRW"),
    ("JP", "JP", "ja-JP", "JPY"),
]

CURRENCIES = ("USD", "EUR", "PLN", "TRY", "UAH", "KRW", "JPY")
DEFAULT_RATES = {
    "USD": 1.0,
    "EUR": 0.9364,
    "PLN": 4.0,
    "TRY": 34.5,
    "UAH": 41.5,
    "KRW": 1385.0,
    "JPY": 152.0,
}

# Только чистые обложки без зелёных плашек Xbox / Series X|S / One / 360
CARD_IMAGE_PRIORITY = ("Poster", "BoxArt", "FeaturePromotionalSquareArt")
BANNER_IMAGE_PRIORITY = ("TitledHeroArt", "SuperHeroArt", "Screenshot", "Poster", "BoxArt")

FALLBACK_GAMES = [
    {"bigId": "9NKX70BBCDRN", "name": "Forza Horizon 5 Standard Edition", "image": "", "banner": "", "gamePass": True, "category": "Racing & flying"},
    {"bigId": "9P3J32CTXLRZ", "name": "ELDEN RING", "image": "", "banner": "", "gamePass": False, "category": "Action & adventure"},
    {"bigId": "BX3M8L83BBRW", "name": "Cyberpunk 2077", "image": "", "banner": "", "gamePass": False, "category": "Role playing"},
]


def fetch_json(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace")), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:
        return None, str(e)


def load_json_file(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def fetch_fx_rates(prev_rates):
    data, err = fetch_json("https://open.er-api.com/v6/latest/USD", timeout=15)
    raw = data.get("rates") if isinstance(data, dict) else None
    source = "open.er-api.com"
    if err or not isinstance(raw, dict):
        print(f"[WARN] FX API error ({err or 'bad response'}), using fallback rates.")
        raw = prev_rates if isinstance(prev_rates, dict) else {}
        source = "fallback"

    values = {}
    for code in CURRENCIES:
        val = raw.get(code)
        if val is None and isinstance(prev_rates, dict):
            val = prev_rates.get(code)
        if val is None:
            val = DEFAULT_RATES[code]
        try:
            num = float(val)
            values[code] = round(num, 6) if num > 0 else DEFAULT_RATES[code]
        except (TypeError, ValueError):
            values[code] = DEFAULT_RATES[code]

    values["USD"] = 1.0
    return {"base": "USD", "source": source, "values": values}


def fetch_products_batch(big_ids, market, lang):
    url = (
        "https://displaycatalog.mp.microsoft.com/v7.0/products"
        f"?bigIds={','.join(big_ids)}&market={market}&languages={lang}"
    )
    data, err = fetch_json(url, timeout=25)
    if err or not isinstance(data, dict):
        print(f"  [ERROR] {market}/{lang} batch ({len(big_ids)}): {err or 'empty'}")
        return {}, False

    out = {}
    for prod in data.get("Products") or []:
        pid = str(prod.get("ProductId") or "").strip().upper()
        if pid:
            out[pid] = prod
    return out, True


def extract_best_offer(product, default_currency):
    best = None
    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        for av in sku_block.get("Availabilities") or []:
            actions = av.get("Actions") or []
            price_info = (av.get("OrderManagementData") or {}).get("Price") or {}
            list_price = float(price_info.get("ListPrice") or 0)
            msrp = float(price_info.get("MSRP") or 0)
            currency = price_info.get("CurrencyCode") or default_currency
            if "Purchase" in actions and list_price > 0:
                if msrp < list_price:
                    msrp = list_price
                offer = {
                    "price": round(list_price, 2),
                    "msrp": round(msrp, 2),
                    "currency": currency,
                }
                if best is None or offer["price"] < best["price"]:
                    best = offer
    return best


def extract_images(product):
    loc_list = product.get("LocalizedProperties") or []
    loc = loc_list[0] if loc_list else {}
    by_purpose = {}
    for img in loc.get("Images") or []:
        if not isinstance(img, dict):
            continue
        uri = img.get("Uri")
        if not uri:
            continue
        if uri.startswith("//"):
            uri = "https:" + uri
        purpose = str(img.get("ImagePurpose") or "")
        area = int(img.get("Width") or 0) * int(img.get("Height") or 0)
        prev = by_purpose.get(purpose)
        if prev is None or area > prev[0]:
            by_purpose[purpose] = (area, uri)

    card_img = ""
    for p in CARD_IMAGE_PRIORITY:
        if p in by_purpose:
            card_img = by_purpose[p][1]
            break

    banner_img = ""
    for p in BANNER_IMAGE_PRIORITY:
        if p in by_purpose:
            banner_img = by_purpose[p][1]
            break

    return card_img, banner_img or card_img


def fetch_english_metadata(big_ids):
    meta = {}
    for i in range(0, len(big_ids), BATCH_SIZE):
        chunk = big_ids[i:i + BATCH_SIZE]
        batch, _ = fetch_products_batch(chunk, "US", "en-US")
        for pid, prod in batch.items():
            loc = (prod.get("LocalizedProperties") or [{}])[0]
            props = prod.get("Properties") or {}
            card_img, banner_img = extract_images(prod)
            meta[pid] = {
                "name": str(loc.get("ProductTitle") or "").strip(),
                "category": str(props.get("Category") or "").strip(),
                "image": card_img,
                "banner": banner_img,
            }
        time.sleep(REQUEST_DELAY)

    missing = [
        bid for bid in big_ids
        if bid not in meta or not meta[bid]["name"] or not meta[bid]["image"] or not meta[bid]["banner"]
    ]
    for i in range(0, len(missing), BATCH_SIZE):
        chunk = missing[i:i + BATCH_SIZE]
        batch, _ = fetch_products_batch(chunk, "PL", "en-US")
        for pid, prod in batch.items():
            loc = (prod.get("LocalizedProperties") or [{}])[0]
            props = prod.get("Properties") or {}
            card_img, banner_img = extract_images(prod)
            prev = meta.get(pid, {})
            meta[pid] = {
                "name": prev.get("name") or str(loc.get("ProductTitle") or "").strip(),
                "category": prev.get("category") or str(props.get("Category") or "").strip(),
                "image": prev.get("image") or card_img,
                "banner": prev.get("banner") or banner_img,
            }
        time.sleep(REQUEST_DELAY)

    return meta


def main():
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"=== UPDATE PRICES ({now_utc}) ===")

    prev_data = load_json_file(PRICES_FILE, {})
    prev_games = prev_data.get("games") if isinstance(prev_data, dict) else {}
    prev_rates = ((prev_data.get("rates") or {}).get("values")) if isinstance(prev_data, dict) else {}

    games_data = load_json_file(GAMES_FILE, {})
    catalog = games_data.get("games") if isinstance(games_data, dict) else None
    if not isinstance(catalog, list) or not catalog:
        print(f"[WARN] {GAMES_FILE} пуст или не найден, используем базовый список из 3 игр.")
        catalog = FALLBACK_GAMES

    big_ids = [str(g["bigId"]).strip().upper() for g in catalog if g.get("bigId")]
    print(f"Игр в каталоге: {len(big_ids)}")

    rates = fetch_fx_rates(prev_rates)
    print(f"Курсы валют ({rates['source']}): {rates['values']}")

    # Строго английские названия и свежие чистые обложки (без старого кэша из games.json)
    en_meta = fetch_english_metadata(big_ids)

    games_out = {}
    for g in catalog:
        bid = str(g["bigId"]).strip().upper()
        em = en_meta.get(bid, {})
        games_out[bid] = {
            "name": em.get("name") or g.get("name") or bid,
            "image": em.get("image") or "",
            "banner": em.get("banner") or em.get("image") or "",
            "gamePass": bool(g.get("gamePass")),
            "category": em.get("category") or g.get("category") or "",
            "prices": {},
        }

    # Региональные цены (пакетами по 20 ID)
    region_counts = {}
    for region_code, market, lang, default_curr in REGIONS:
        found = 0
        for i in range(0, len(big_ids), BATCH_SIZE):
            chunk = big_ids[i:i + BATCH_SIZE]
            batch, ok = fetch_products_batch(chunk, market, lang)
            time.sleep(REQUEST_DELAY)
            for bid in chunk:
                if not ok:
                    prev_entry = ((prev_games.get(bid) or {}).get("prices") or {}).get(region_code)
                    if prev_entry:
                        games_out[bid]["prices"][region_code] = prev_entry
                        found += 1
                    continue
                prod = batch.get(bid)
                if not prod:
                    continue
                offer = extract_best_offer(prod, default_curr)
                if offer:
                    games_out[bid]["prices"][region_code] = offer
                    found += 1
                if region_code == "PL" and (not games_out[bid]["image"] or not games_out[bid]["banner"]):
                    c_img, b_img = extract_images(prod)
                    games_out[bid]["image"] = games_out[bid]["image"] or c_img
                    games_out[bid]["banner"] = games_out[bid]["banner"] or b_img
        region_counts[region_code] = found
        print(f"  {region_code}: получено цен {found}/{len(big_ids)}")

    output = {
        "updated_at": now_utc,
        "rates": rates,
        "games": games_out,
    }
    with open(PRICES_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, separators=(",", ":"))

    size_kb = os.path.getsize(PRICES_FILE) / 1024
    with_img = sum(1 for g in games_out.values() if g["image"])
    print(f"\nГотово: {PRICES_FILE} ({size_kb:.1f} KB) | игр: {len(games_out)} | с обложками: {with_img} | цены: {region_counts}")


if __name__ == "__main__":
    main()
