import json
import re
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
    "Accept-Language": "pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7",
}

MARKET = "PL"
LANG = "pl-PL"
KNOWN_IDS = ["9NKX70BBCDRN", "9P3J32CTXLRZ", "BX3M8L83BBRW"]
MAX_NEW_VALIDATE = 20
BIG_ID_RE = re.compile(r"^[A-Z0-9]{12}$")

STORE_LINK_RE = re.compile(
    r"/games/store/[^\"'<>\s/?#]+/([A-Za-z0-9]{12})",
    re.IGNORECASE,
)
JSON_ID_RE = re.compile(
    r'"(?:bigId|productId|BigId|ProductId)"\s*:\s*"([A-Za-z0-9]{12})"',
)

# 1. Тест вариантов поиска / autosuggest (неофициальные и кандидатные адреса)
SEARCH_SOURCES = [
    {
        "name": "displaycatalog autosuggest (PL, без productFamilyNames)",
        "kind": "json",
        "url": (
            "https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/autosuggest"
            "?market=PL&languages=pl-PL&query=witcher"
        ),
    },
    {
        "name": "displaycatalog autosuggest (US, Games)",
        "kind": "json",
        "url": (
            "https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/autosuggest"
            "?market=US&languages=en-US&productFamilyNames=Games&query=witcher"
        ),
    },
    {
        "name": "displaycatalog autosuggest (US, без productFamilyNames)",
        "kind": "json",
        "url": (
            "https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/autosuggest"
            "?market=US&languages=en-US&query=witcher"
        ),
    },
    {
        "name": "storeedgefd autosuggest (PL, Xbox) [кандидат]",
        "kind": "json",
        "url": (
            "https://storeedgefd.dsx.mp.microsoft.com/v9.0/autosuggest"
            "?market=PL&locale=pl-PL&deviceFamily=Windows.Xbox&query=witcher"
        ),
    },
    {
        "name": "msstoreapiprod autosuggest (PL) [кандидат]",
        "kind": "json",
        "url": (
            "https://www.microsoft.com/msstoreapiprod/api/autosuggest"
            "?market=pl-pl&language=pl&query=witcher"
        ),
    },
]

# 2. Альтернативные списки каталогов и веб-страницы xbox.com [кандидаты]
LIST_SOURCES = [
    {
        "name": "Game Pass SIGL #1 (US, кандидат Console)",
        "kind": "json",
        "url": (
            "https://catalog.gamepass.com/sigls/v2"
            "?id=f6f1f99f-9b49-4ccd-b3bf-4d9767a77f5e&language=en-us&market=US"
        ),
    },
    {
        "name": "Game Pass SIGL #2 (PL, кандидат All/Ultimate)",
        "kind": "json",
        "url": (
            "https://catalog.gamepass.com/sigls/v2"
            "?id=29a81209-df6f-41fd-a528-2ae6b91f719c&language=pl-pl&market=PL"
        ),
    },
    {
        "name": "storeedgefd Deal (PL, кандидат)",
        "kind": "json",
        "url": (
            "https://storeedgefd.dsx.mp.microsoft.com/v9.0/recommendations/collections/Computed/Deal"
            "?market=PL&locale=pl-PL&mediaType=Games&deviceFamily=Windows.Xbox&count=25"
        ),
    },
    {
        "name": "xbox.com sales page HTML (PL)",
        "kind": "html",
        "url": "https://www.xbox.com/pl-pl/promotions/sales/sales-and-specials",
    },
    {
        "name": "xbox.com all-games console HTML (PL)",
        "kind": "html",
        "url": "https://www.xbox.com/pl-pl/games/all-games/console",
    },
]

IMAGE_PRIORITY = ("Poster", "BoxArt", "FeaturePromotionalSquareArt", "TitledHeroArt")


def fetch_raw(url, timeout=15):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            return resp.status, text, None
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200].replace("\n", " ")
        return e.code, "", f"HTTP {e.code}: {body}"
    except Exception as e:
        return None, "", str(e)


def dedupe_ids(raw_ids):
    out = []
    seen = set()
    for val in raw_ids:
        code = str(val).strip().upper()
        if BIG_ID_RE.match(code) and code not in seen:
            seen.add(code)
            out.append(code)
    return out


def extract_ids_from_json(data):
    found = []

    def handle_obj(obj):
        if not isinstance(obj, dict):
            return
        for key in ("ProductId", "productId", "BigId", "bigId", "Id", "id"):
            val = obj.get(key)
            if isinstance(val, str) and BIG_ID_RE.match(val.strip().upper()):
                found.append(val)
        metas = obj.get("Metas")
        if isinstance(metas, list):
            for meta in metas:
                if isinstance(meta, dict) and meta.get("Key") in ("BigCatalogId", "ProductId"):
                    val = meta.get("Value")
                    if isinstance(val, str) and BIG_ID_RE.match(val.strip().upper()):
                        found.append(val)

    if isinstance(data, list):
        for item in data:
            handle_obj(item)
    elif isinstance(data, dict):
        items = data.get("Items")
        if isinstance(items, list):
            for item in items:
                handle_obj(item)

        results = data.get("Results")
        if isinstance(results, list):
            for group in results:
                if not isinstance(group, dict):
                    continue
                for prod in group.get("Products") or []:
                    handle_obj(prod)

        result_sets = data.get("ResultSets")
        if isinstance(result_sets, list):
            for rset in result_sets:
                if not isinstance(rset, dict):
                    continue
                for sug in rset.get("Suggests") or []:
                    handle_obj(sug)

        payload = data.get("Payload")
        if isinstance(payload, dict):
            for key in ("SearchResults", "Cards", "Products"):
                arr = payload.get(key)
                if isinstance(arr, list):
                    for item in arr:
                        handle_obj(item)

    return dedupe_ids(found)


def extract_ids_from_html(text):
    link_ids = dedupe_ids(STORE_LINK_RE.findall(text))
    json_ids = dedupe_ids(JSON_ID_RE.findall(text))
    merged = dedupe_ids(link_ids + json_ids)
    return merged, len(link_ids), len(json_ids)


def summarize_images(images):
    by_purpose = {}
    for img in images:
        if not isinstance(img, dict):
            continue
        uri = img.get("Uri")
        if not uri:
            continue
        if uri.startswith("//"):
            uri = "https:" + uri
        purpose = str(img.get("ImagePurpose") or "?")
        w = int(img.get("Width") or 0)
        h = int(img.get("Height") or 0)
        area = w * h
        prev = by_purpose.get(purpose)
        if prev is None or area > prev["area"]:
            by_purpose[purpose] = {"purpose": purpose, "w": w, "h": h, "area": area, "url": uri}

    selected = None
    for target in IMAGE_PRIORITY:
        if target in by_purpose:
            selected = by_purpose[target]
            break

    return by_purpose, selected


def fetch_batch(big_ids):
    url = (
        "https://displaycatalog.mp.microsoft.com/v7.0/products"
        f"?bigIds={','.join(big_ids)}&market={MARKET}&languages={LANG}"
    )
    status, text, err = fetch_raw(url, timeout=20)
    if err:
        print(f"  [BATCH ERROR] {err}")
        return []
    try:
        data = json.loads(text)
    except ValueError as e:
        print(f"  [BATCH JSON ERROR] {e}")
        return []

    products = data.get("Products") or []
    print(f"  [BATCH OK] HTTP {status}: запрошено {len(big_ids)}, получено {len(products)}")

    parsed = []
    for product in products:
        pid = str(product.get("ProductId") or "?").upper()
        pkind = str(product.get("ProductKind") or "?")
        props = product.get("Properties") or {}
        category = str(props.get("Category") or "?")
        loc_list = product.get("LocalizedProperties") or []
        loc = loc_list[0] if loc_list else {}
        title = str(loc.get("ProductTitle") or "?")
        by_purpose, best_img = summarize_images(loc.get("Images") or [])

        best_offer = None
        for sku_block in product.get("DisplaySkuAvailabilities") or []:
            for av in sku_block.get("Availabilities") or []:
                actions = av.get("Actions") or []
                order_data = av.get("OrderManagementData") or {}
                price_info = order_data.get("Price") or {}
                list_price = price_info.get("ListPrice", 0) or 0
                msrp = price_info.get("MSRP", 0) or 0
                currency = price_info.get("CurrencyCode") or ""
                if "Purchase" in actions and list_price > 0:
                    offer = {
                        "price": float(list_price),
                        "msrp": float(msrp) if msrp > 0 else float(list_price),
                        "currency": currency,
                    }
                    if best_offer is None or offer["price"] < best_offer["price"]:
                        best_offer = offer

        parsed.append({
            "id": pid,
            "title": title,
            "kind": pkind,
            "category": category,
            "offer": best_offer,
            "images_by_purpose": by_purpose,
            "best_img": best_img,
        })

    return parsed


def run_probe_group(title, sources, pool, pool_seen):
    print(f"\n--- {title} ---")
    for src in sources:
        print(f"\n[{src['name']}]")
        status, text, err = fetch_raw(src["url"], timeout=15)
        if err:
            print(f"  ОШИБКА: {err}")
            continue

        if src["kind"] == "html":
            ids, link_cnt, json_cnt = extract_ids_from_html(text)
            print(
                f"  HTTP {status} | {len(text)} симв. | BigId: {len(ids)} "
                f"(ссылки={link_cnt}, JSON={json_cnt})"
            )
            if ids:
                print(f"  Примеры: {ids[:6]}")
            else:
                has_store = "/games/store/" in text.lower()
                print(f"  Упоминание '/games/store/' в HTML: {has_store}")
        else:
            try:
                data = json.loads(text)
            except ValueError:
                print(f"  HTTP {status} | НЕ JSON | фрагмент: {text[:160].replace(chr(10), ' ')}")
                continue
            ids = extract_ids_from_json(data)
            meta = f"keys={list(data.keys())[:8]}" if isinstance(data, dict) else f"list[{len(data)}]"
            print(f"  HTTP {status} | {meta} | BigId: {len(ids)}")
            if ids:
                print(f"  Примеры: {ids[:6]}")
            else:
                snippet = json.dumps(data, ensure_ascii=False)[:240]
                print(f"  Зразок/фрагмент: {snippet}")

        for cid in ids:
            if cid not in pool_seen:
                pool_seen.add(cid)
                pool.append(cid)


def main():
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"=== DRY-RUN V2 АВТОСБОРЩИКА XB PRICE ({now_utc}) ===")
    print("Режим: только проверка (никакие файлы не изменяются)")

    pool = []
    pool_seen = set()

    run_probe_group("1. ПОИСК И AUTOSUGGEST", SEARCH_SOURCES, pool, pool_seen)
    run_probe_group("2. СПИСКИ КАТАЛОГОВ И СТРАНИЦЫ XBOX.COM", LIST_SOURCES, pool, pool_seen)

    print("\n--- 3. ПАКЕТНАЯ ПРОВЕРКА + ОБЛОЖКИ (3 ИЗВЕСТНЫХ ID) ---")
    known_details = fetch_batch(KNOWN_IDS)
    for d in known_details:
        o = d["offer"]
        if o:
            disc = round((1 - o["price"] / o["msrp"]) * 100) if o["msrp"] > o["price"] else 0
            disc_str = f" (-{disc}%)" if disc > 0 else ""
            price_str = f"{o['price']} / {o['msrp']} {o['currency']}{disc_str}"
        else:
            price_str = "нет Purchase > 0"
        print(f"  {d['id']} | {d['title']} | {d['kind']} / {d['category']} | {price_str}")

        purposes = d["images_by_purpose"]
        sizes = ", ".join(
            f"{k}:{v['w']}x{v['h']}" for k, v in sorted(purposes.items())
        )
        print(f"    Типы картинок: {sizes or 'нет'}")
        for key in ("Poster", "BoxArt"):
            if key in purposes:
                print(f"    {key} URL: {purposes[key]['url']}")

    known_set = set(KNOWN_IDS)
    new_pool = [cid for cid in pool if cid not in known_set]

    print(f"\n--- 4. ПАКЕТНАЯ ПРОВЕРКА НОВЫХ КАНДИДАТОВ (всего={len(new_pool)}, лимит={MAX_NEW_VALIDATE}) ---")
    if not new_pool:
        print("  Новых BigId из источников 1–2 пока не получено.")
    else:
        details = fetch_batch(new_pool[:MAX_NEW_VALIDATE])
        buyable = [d for d in details if d["offer"] is not None]
        skipped = [d for d in details if d["offer"] is None]
        kinds = {}
        for d in details:
            key = f"{d['kind']} / {d['category']}"
            kinds[key] = kinds.get(key, 0) + 1
        print(f"  С ценой покупки (>0): {len(buyable)} | Пропущено: {len(skipped)}")
        print(f"  Типы/категории: {kinds}")
        for d in buyable[:10]:
            o = d["offer"]
            disc = round((1 - o["price"] / o["msrp"]) * 100) if o["msrp"] > o["price"] else 0
            disc_str = f" (-{disc}%)" if disc > 0 else ""
            print(f"  [НОВЫЙ] {d['id']} | {d['title']} | {d['kind']} | {o['price']} / {o['msrp']} {o['currency']}{disc_str}")

    print("\n=== КОНЕЦ DRY-RUN V2 (убедись, что в логе видно эту строку) ===")


if __name__ == "__main__":
    main()
