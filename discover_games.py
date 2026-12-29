import json
import os
import re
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
    "Accept": "application/json, text/html;q=0.9, */*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,pl;q=0.8",
}

GAMES_FILE = "games.json"
MAX_GAMES = 105
BATCH_SIZE = 20
REQUEST_DELAY = 0.2

CORE_IDS = [
    "9NKX70BBCDRN",  # Forza Horizon 5 Standard Edition
    "9P3J32CTXLRZ",  # ELDEN RING
    "BX3M8L83BBRW",  # Cyberpunk 2077
]

BIG_ID_RE = re.compile(r"^[A-Z0-9]{12}$")
STORE_LINK_RE = re.compile(
    r"/games/store/[^\"'<>\s/?#]+/([A-Za-z0-9]{12})",
    re.IGNORECASE,
)
JSON_ID_RE = re.compile(
    r'"(?:bigId|productId|BigId|ProductId)"\s*:\s*"([A-Za-z0-9]{12})"',
)
SKIP_TITLE_RE = re.compile(
    r"\b(soundtrack|ost|artbook|upgrade|season pass|expansion pass|virtual currency|"
    r"starter pack|founder'?s pack|coin pack|points pack|closed beta|open beta|"
    r"public test|server slam)\b",
    re.IGNORECASE,
)

HTML_SOURCES = [
    ("xbox.com sales (PL)", "https://www.xbox.com/pl-pl/promotions/sales/sales-and-specials"),
    ("xbox.com all-games (PL)", "https://www.xbox.com/pl-pl/games/all-games/console"),
]

SIGL_SOURCES = [
    (
        "Game Pass SIGL PL",
        "https://catalog.gamepass.com/sigls/v2?id=29a81209-df6f-41fd-a528-2ae6b91f719c&language=pl-pl&market=PL",
    ),
    (
        "Game Pass SIGL US",
        "https://catalog.gamepass.com/sigls/v2?id=f6f1f99f-9b49-4ccd-b3bf-4d9767a77f5e&language=en-us&market=US",
    ),
]

# Только чистые обложки без зелёных плашек Xbox / Series X|S / One / 360
CARD_IMAGE_PRIORITY = ("Poster", "BoxArt", "FeaturePromotionalSquareArt")
BANNER_IMAGE_PRIORITY = ("TitledHeroArt", "SuperHeroArt", "Screenshot", "Poster", "BoxArt")


def fetch_raw(url, timeout=20):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace"), None
    except urllib.error.HTTPError as e:
        return e.code, "", f"HTTP {e.code}"
    except Exception as e:
        return None, "", str(e)


def load_json_file(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def dedupe_ids(raw_ids):
    out = []
    seen = set()
    for val in raw_ids:
        code = str(val).strip().upper()
        if BIG_ID_RE.match(code) and code not in seen:
            seen.add(code)
            out.append(code)
    return out


def normalize_title(title):
    return re.sub(r"[^a-z0-9]+", " ", str(title or "").lower()).strip()


def extract_ids_from_html(text):
    return dedupe_ids(STORE_LINK_RE.findall(text) + JSON_ID_RE.findall(text))


def extract_ids_from_sigl(data):
    if not isinstance(data, list):
        return []
    raw = []
    for item in data:
        if isinstance(item, dict) and item.get("id"):
            raw.append(item["id"])
    return dedupe_ids(raw)


def fetch_products_batch(big_ids, market, lang):
    if not big_ids:
        return {}, True
    url = (
        "https://displaycatalog.mp.microsoft.com/v7.0/products"
        f"?bigIds={','.join(big_ids)}&market={market}&languages={lang}"
    )
    _, text, err = fetch_raw(url, timeout=25)
    if err:
        print(f"  [ERROR] {market}/{lang} batch ({len(big_ids)} IDs): {err}")
        return {}, False
    try:
        data = json.loads(text)
    except ValueError as e:
        print(f"  [JSON ERROR] {market}/{lang}: {e}")
        return {}, False

    result = {}
    for prod in data.get("Products") or []:
        pid = str(prod.get("ProductId") or "").strip().upper()
        if pid:
            result[pid] = prod
    return result, True


def extract_best_offer(product):
    best = None
    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        for av in sku_block.get("Availabilities") or []:
            actions = av.get("Actions") or []
            price_info = (av.get("OrderManagementData") or {}).get("Price") or {}
            list_price = float(price_info.get("ListPrice") or 0)
            msrp = float(price_info.get("MSRP") or 0)
            if "Purchase" in actions and list_price > 0:
                if msrp < list_price:
                    msrp = list_price
                offer = {
                    "price": list_price,
                    "msrp": msrp,
                    "currency": price_info.get("CurrencyCode") or "",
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


def extract_meta(product):
    loc_list = product.get("LocalizedProperties") or []
    loc = loc_list[0] if loc_list else {}
    props = product.get("Properties") or {}
    title = str(loc.get("ProductTitle") or "").strip()
    category = str(props.get("Category") or "").strip()
    card_img, banner_img = extract_images(product)
    return title, category, card_img, banner_img


def fetch_english_metadata(big_ids, pl_products):
    us_map = {}
    for i in range(0, len(big_ids), BATCH_SIZE):
        chunk = big_ids[i:i + BATCH_SIZE]
        batch_data, _ = fetch_products_batch(chunk, "US", "en-US")
        us_map.update(batch_data)
        time.sleep(REQUEST_DELAY)

    missing_ids = []
    for bid in big_ids:
        prod = us_map.get(bid)
        if not prod:
            missing_ids.append(bid)
            continue
        title, _, card_img, banner_img = extract_meta(prod)
        if not title or not card_img or not banner_img:
            missing_ids.append(bid)

    pl_en_map = {}
    for i in range(0, len(missing_ids), BATCH_SIZE):
        chunk = missing_ids[i:i + BATCH_SIZE]
        batch_data, _ = fetch_products_batch(chunk, "PL", "en-US")
        pl_en_map.update(batch_data)
        time.sleep(REQUEST_DELAY)

    meta = {}
    for bid in big_ids:
        us_prod = us_map.get(bid)
        pl_en_prod = pl_en_map.get(bid)
        pl_prod = pl_products.get(bid)
        primary = us_prod or pl_en_prod or pl_prod
        if not primary:
            continue

        title, category, card_img, banner_img = extract_meta(primary)
        for fb in (pl_en_prod, pl_prod):
            if fb and (not title or not category or not card_img or not banner_img):
                fb_title, fb_cat, fb_card, fb_banner = extract_meta(fb)
                title = title or fb_title
                category = category or fb_cat
                card_img = card_img or fb_card
                banner_img = banner_img or fb_banner

        meta[bid] = {
            "name": title,
            "category": category,
            "image": card_img,
            "banner": banner_img or card_img,
        }
    return meta


def main():
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"=== DISCOVER GAMES ({now_utc}) | лимит: {MAX_GAMES} ===")

    existing_data = load_json_file(GAMES_FILE, {})
    existing_games = existing_data.get("games") if isinstance(existing_data, dict) else []
    if not isinstance(existing_games, list):
        existing_games = []

    selected = []
    seen_ids = set()
    seen_titles = set()

    for g in existing_games:
        bid = str(g.get("bigId") or "").strip().upper()
        if not BIG_ID_RE.match(bid) or bid in seen_ids:
            continue
        selected.append({
            "bigId": bid,
            "name": str(g.get("name") or bid).strip(),
            "category": str(g.get("category") or "").strip(),
            "image": "",
            "banner": "",
            "gamePass": bool(g.get("gamePass")),
        })
        seen_ids.add(bid)
        norm = normalize_title(g.get("name"))
        if norm:
            seen_titles.add(norm)
        if len(selected) >= MAX_GAMES:
            break

    print(f"Сохранено из существующего {GAMES_FILE}: {len(selected)}")

    # Обновляем чистые обложки (без плашек Xbox) и английские названия для текущих игр
    if selected:
        existing_bids = [g["bigId"] for g in selected]
        refreshed = fetch_english_metadata(existing_bids, {})
        for g in selected:
            info = refreshed.get(g["bigId"])
            if not info:
                continue
            if info["name"]:
                g["name"] = info["name"]
            if info["category"]:
                g["category"] = info["category"]
            g["image"] = info["image"]
            g["banner"] = info["banner"]

    # Обновляем метки Game Pass из SIGL
    gamepass_ids = set()
    sigl_ordered = []
    for name, url in SIGL_SOURCES:
        _, text, err = fetch_raw(url, timeout=20)
        if err:
            print(f"  [WARN] {name}: {err}")
            continue
        try:
            ids = extract_ids_from_sigl(json.loads(text))
        except ValueError:
            ids = []
        print(f"  [SIGL] {name}: {len(ids)} ID")
        gamepass_ids.update(ids)
        sigl_ordered.extend(ids)

    if gamepass_ids:
        for g in selected:
            g["gamePass"] = g["bigId"] in gamepass_ids

    if len(selected) < MAX_GAMES:
        html_ids = []
        for name, url in HTML_SOURCES:
            _, text, err = fetch_raw(url, timeout=20)
            if err:
                print(f"  [WARN] {name}: {err}")
                continue
            ids = extract_ids_from_html(text)
            print(f"  [HTML] {name}: {len(ids)} ID")
            html_ids.extend(ids)

        candidates = [
            cid for cid in dedupe_ids(CORE_IDS + html_ids + sigl_ordered)
            if cid not in seen_ids
        ]
        print(f"Уникальных новых кандидатов к проверке: {len(candidates)}")

        for i in range(0, len(candidates), BATCH_SIZE):
            if len(selected) >= MAX_GAMES:
                break
            chunk = candidates[i:i + BATCH_SIZE]
            pl_products, ok = fetch_products_batch(chunk, "PL", "pl-PL")
            time.sleep(REQUEST_DELAY)
            if not ok:
                continue

            valid_ids = []
            for cid in chunk:
                prod = pl_products.get(cid)
                if not prod:
                    continue
                if str(prod.get("ProductKind") or "") != "Game":
                    continue
                if extract_best_offer(prod) is None:
                    continue
                valid_ids.append(cid)

            if not valid_ids:
                continue

            en_meta = fetch_english_metadata(valid_ids, pl_products)
            for cid in valid_ids:
                if len(selected) >= MAX_GAMES:
                    break
                info = en_meta.get(cid)
                if not info or not info["name"]:
                    continue
                if SKIP_TITLE_RE.search(info["name"]):
                    continue
                norm = normalize_title(info["name"])
                if norm and norm in seen_titles:
                    continue

                selected.append({
                    "bigId": cid,
                    "name": info["name"],
                    "category": info["category"],
                    "image": info["image"],
                    "banner": info["banner"],
                    "gamePass": cid in gamepass_ids,
                })
                seen_ids.add(cid)
                if norm:
                    seen_titles.add(norm)

            print(f"  Прогресс: {len(selected)}/{MAX_GAMES}")
    else:
        print(f"Лимит {MAX_GAMES} уже достигнут — новые ID не добираем.")

    output = {
        "updated_at": now_utc,
        "max_games": MAX_GAMES,
        "count": len(selected),
        "games": selected,
    }
    with open(GAMES_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    gp_count = sum(1 for g in selected if g["gamePass"])
    with_img = sum(1 for g in selected if g["image"])
    print(f"\nСохранено в {GAMES_FILE}: {len(selected)} игр (Game Pass: {gp_count}, с постером: {with_img})")
    for g in selected[:10]:
        gp = " [GP]" if g["gamePass"] else ""
        print(f"  - {g['bigId']} | {g['name']}{gp}")


if __name__ == "__main__":
    main()
