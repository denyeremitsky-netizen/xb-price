import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}

MARKET = "PL"
LANG = "pl-PL"
BATCH_SIZE = 20
MAX_VALIDATE = 40
BIG_ID_RE = re.compile(r"^[A-Z0-9]{12}$")

# Кандидатні неофіційні адреси вітрин та пошуку Microsoft Store для живої перевірки
SOURCES = [
    {
        "name": "Deals (знижки PL, Xbox)",
        "kind": "list",
        "url": (
            f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/Deal"
            f"?Market={MARKET}&Language={LANG}&ItemTypes=Game&deviceFamily=Windows.Xbox&count=50&skipitems=0"
        ),
    },
    {
        "name": "TopPaid (топ платних PL, Xbox)",
        "kind": "list",
        "url": (
            f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/TopPaid"
            f"?Market={MARKET}&Language={LANG}&ItemTypes=Game&deviceFamily=Windows.Xbox&count=50&skipitems=0"
        ),
    },
    {
        "name": "New (новинки PL, Xbox)",
        "kind": "list",
        "url": (
            f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/New"
            f"?Market={MARKET}&Language={LANG}&ItemTypes=Game&deviceFamily=Windows.Xbox&count=50&skipitems=0"
        ),
    },
    {
        "name": "Autosuggest (тест пошуку 'witcher')",
        "kind": "suggest",
        "url": (
            f"https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/autosuggest"
            f"?market={MARKET}&languages={LANG}&productFamilyNames=Games&query=witcher"
        ),
    },
]

PREFERRED_IMAGE_PURPOSES = ("BoxArt", "Poster", "FeaturePromotionalSquareArt", "TitledHeroArt")


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw), None
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:250].replace("\n", " ")
        return e.code, None, f"HTTP {e.code}: {body}"
    except Exception as e:
        return None, None, str(e)


def extract_ids(data, kind):
    raw_ids = []
    if not isinstance(data, dict):
        return raw_ids

    if kind == "list":
        items = data.get("Items")
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and item.get("Id"):
                    raw_ids.append(item["Id"])
    elif kind == "suggest":
        results = data.get("Results")
        if isinstance(results, list):
            for group in results:
                if not isinstance(group, dict):
                    continue
                for prod in group.get("Products") or []:
                    if isinstance(prod, dict) and prod.get("ProductId"):
                        raw_ids.append(prod["ProductId"])

    valid = []
    seen = set()
    for rid in raw_ids:
        code = str(rid).strip().upper()
        if BIG_ID_RE.match(code) and code not in seen:
            seen.add(code)
            valid.append(code)
    return valid


def load_existing_ids():
    try:
        with open("prices.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return {k.upper() for k in (data.get("games") or {}).keys()}
    except Exception:
        return set()


def pick_sample_image(images):
    purposes = sorted(
        {img.get("ImagePurpose", "?") for img in images if isinstance(img, dict)}
    )
    sample_url = None
    sample_purpose = None

    for target in PREFERRED_IMAGE_PURPOSES:
        for img in images:
            if isinstance(img, dict) and img.get("ImagePurpose") == target and img.get("Uri"):
                sample_url = img["Uri"]
                sample_purpose = target
                break
        if sample_url:
            break

    if not sample_url:
        for img in images:
            if isinstance(img, dict) and img.get("Uri"):
                sample_url = img["Uri"]
                sample_purpose = img.get("ImagePurpose", "?")
                break

    if sample_url and sample_url.startswith("//"):
        sample_url = "https:" + sample_url

    return purposes, sample_purpose, sample_url


def fetch_batch(big_ids):
    url = (
        f"https://displaycatalog.mp.microsoft.com/v7.0/products"
        f"?bigIds={','.join(big_ids)}&market={MARKET}&languages={LANG}"
    )
    status, data, err = fetch_json(url)
    if err or not isinstance(data, dict):
        print(f"  [BATCH ERROR] {err or 'порожня відповідь'}")
        return []

    products = data.get("Products") or []
    print(f"  [BATCH OK] HTTP {status}: запитано {len(big_ids)}, отримано {len(products)}")

    parsed = []
    for product in products:
        pid = str(product.get("ProductId") or "?").upper()
        pkind = str(product.get("ProductKind") or "?")
        props = product.get("Properties") or {}
        category = str(props.get("Category") or "?")
        loc_list = product.get("LocalizedProperties") or []
        loc = loc_list[0] if loc_list else {}
        title = loc.get("ProductTitle") or "?"
        purposes, img_purpose, img_url = pick_sample_image(loc.get("Images") or [])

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
            "image_purposes": purposes,
            "sample_img_purpose": img_purpose,
            "sample_img_url": img_url,
        })

    return parsed


def main():
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"=== DRY-RUN АВТОЗБІРЩИКА XB PRICE ({now_utc}) ===")
    print("Режим: тільки перевірка (жодні файли не змінюються)\n")

    existing_ids = load_existing_ids()
    print(f"Уже є в prices.json: {len(existing_ids)} ID ({sorted(existing_ids)})\n")

    pool = []
    pool_seen = set()

    print("--- 1. ПЕРЕВІРКА ДЖЕРЕЛ ---")
    for src in SOURCES:
        print(f"\n[{src['name']}]")
        status, data, err = fetch_json(src["url"])
        if err:
            print(f"  ПОМИЛКА: {err}")
            continue

        keys = list(data.keys()) if isinstance(data, dict) else [type(data).__name__]
        ids = extract_ids(data, src["kind"])
        print(f"  HTTP {status} | keys={keys[:10]} | знайдено BigId: {len(ids)}")

        if ids:
            print(f"  Перші 5 ID: {ids[:5]}")
            for cid in ids:
                if cid not in pool_seen:
                    pool_seen.add(cid)
                    pool.append(cid)
        else:
            snippet = json.dumps(data, ensure_ascii=False)[:280]
            print(f"  Зразок відповіді: {snippet}")

    print(f"\n--- 2. ПАКЕТНА ПЕРЕВІРКА В DISPLAYCATALOG (ліміт: {MAX_VALIDATE}) ---")
    print(f"Унікальних кандидатів зібрано: {len(pool)}")
    if not pool:
        print("Жодного BigId не отримано — потрібно скоригувати адреси або формат розбору.")
        return

    to_check = pool[:MAX_VALIDATE]
    details = []
    for i in range(0, len(to_check), BATCH_SIZE):
        chunk = to_check[i:i + BATCH_SIZE]
        details.extend(fetch_batch(chunk))

    buyable = [d for d in details if d["offer"] is not None]
    skipped = [d for d in details if d["offer"] is None]
    new_buyable = [d for d in buyable if d["id"] not in existing_ids]

    kinds_count = {}
    for d in details:
        k = f"{d['kind']} / {d['category']}"
        kinds_count[k] = kinds_count.get(k, 0) + 1

    print(f"\n--- 3. ПІДСУМКИ ---")
    print(f"Перевірено товарів: {len(details)}")
    print(f"Із ціною покупки (>0): {len(buyable)} (нових: {len(new_buyable)})")
    print(f"Без ціни покупки: {len(skipped)}")
    print(f"Розподіл типів/категорій: {kinds_count}")

    print("\nПерші 15 товарів із ціною покупки:")
    for d in buyable[:15]:
        o = d["offer"]
        disc = round((1 - o["price"] / o["msrp"]) * 100) if o["msrp"] > o["price"] else 0
        tag = "ВЖЕ Є" if d["id"] in existing_ids else "НОВИЙ"
        disc_str = f" (-{disc}%)" if disc > 0 else ""
        print(
            f"  [{tag}] {d['id']} | {d['title']} | {d['kind']} | "
            f"{o['price']} / {o['msrp']} {o['currency']}{disc_str}"
        )

    if skipped:
        print("\nПерші 5 пропущених (немає Purchase > 0):")
        for d in skipped[:5]:
            print(f"  [SKIP] {d['id']} | {d['title']} | {d['kind']} / {d['category']}")

    img_sample = next((d for d in buyable if d["sample_img_url"]), None)
    print("\n--- 4. ПЕРЕВІРКА ОБКЛАДИНОК ---")
    if img_sample:
        print(f"  Приклад ({img_sample['title']}): типи={img_sample['image_purposes']}")
        print(f"  Обраний тип: {img_sample['sample_img_purpose']}")
        print(f"  URL: {img_sample['sample_img_url']}")
    else:
        print("  Посилань на обкладинки у вибірці не знайдено.")

    print("\n=== КІНЕЦЬ DRY-RUN (переконайся, що в логу видно цей рядок) ===")


if __name__ == "__main__":
    main()
