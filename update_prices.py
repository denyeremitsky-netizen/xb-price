import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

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
HISTORY_FILE = "history.json"
BATCH_SIZE = 20
REQUEST_DELAY = 0.2
MAX_HISTORY_POINTS = 120

# UA идёт последним, чтобы к моменту запроса мы уже знали все игры Play Anywhere
REGIONS = [
    ("PL", "PL", "pl-PL", "PLN"),
    ("TR", "TR", "tr-TR", "TRY"),
    ("KR", "KR", "ko-KR", "KRW"),
    ("JP", "JP", "ja-JP", "JPY"),
    ("UA", "UA", "uk-UA", "UAH"),
]

CONSOLE_ORDER = ("XS", "One", "360", "OG")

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


def normalize_token(val):
    return re.sub(r"[^a-z0-9]+", "", str(val or "").lower())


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
    if not big_ids:
        return {}, True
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


def parse_sale_end(raw_end, now_dt):
    if not raw_end:
        return None
    try:
        clean = re.sub(r"\.\d+", "", str(raw_end).strip()).replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt = dt.astimezone(timezone.utc)
    except Exception:
        return None

    # Отсеиваем прошедшие даты и фиктивные заглушки Microsoft (например, 9998-12-30)
    if dt <= now_dt or dt.year >= 2090 or dt > now_dt + timedelta(days=400):
        return None
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def extract_best_offer(product, default_currency, now_dt):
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
                if offer["price"] < offer["msrp"]:
                    end_iso = parse_sale_end((av.get("Conditions") or {}).get("EndDate"), now_dt)
                    if end_iso:
                        offer["end"] = end_iso
                if (
                    best is None
                    or offer["price"] < best["price"]
                    or (offer["price"] == best["price"] and "end" in offer and "end" not in best)
                ):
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


def extract_platform_meta(product):
    props = product.get("Properties") or {}
    attrs = set()

    for item in props.get("Attributes") or []:
        if isinstance(item, dict) and item.get("Name"):
            attrs.add(normalize_token(item["Name"]))
        elif isinstance(item, str):
            attrs.add(normalize_token(item))

    is_xpa = bool(props.get("XboxXpa") is True or props.get("XboxPlayAnywhere") is True)
    if attrs & {"xpa", "xboxplayanywhere", "playanywhere"}:
        is_xpa = True

    purchase_platforms = set()
    any_platforms = set()
    pkg_platforms = set()

    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        sku = sku_block.get("Sku") or {}
        sku_props = sku.get("Properties") or {}

        if sku_props.get("XboxXpa") is True or sku_props.get("XboxPlayAnywhere") is True:
            is_xpa = True

        for item in sku_props.get("Attributes") or []:
            if isinstance(item, dict) and item.get("Name"):
                tok = normalize_token(item["Name"])
                attrs.add(tok)
                if tok in {"xpa", "xboxplayanywhere", "playanywhere"}:
                    is_xpa = True

        for pkg in sku_props.get("Packages") or []:
            if not isinstance(pkg, dict):
                continue
            for dep in pkg.get("PlatformDependencies") or []:
                if isinstance(dep, dict) and dep.get("PlatformName"):
                    pkg_platforms.add(str(dep["PlatformName"]).strip().lower())

        for av in sku_block.get("Availabilities") or []:
            actions = av.get("Actions") or []
            allowed = ((av.get("Conditions") or {}).get("ClientConditions") or {}).get("AllowedPlatforms") or []
            is_buy_or_install = "Purchase" in actions or "Install" in actions
            for plat in allowed:
                if isinstance(plat, dict) and plat.get("PlatformName"):
                    pname = str(plat["PlatformName"]).strip().lower()
                    any_platforms.add(pname)
                    if is_buy_or_install:
                        purchase_platforms.add(pname)

    # Поколения консолей: XS, One, 360, OG
    consoles = set()
    gen_tokens = []
    for key in ("XboxConsoleGenCompatible", "XboxConsoleGenOptimized"):
        val = props.get(key)
        if isinstance(val, list):
            gen_tokens.extend(normalize_token(x) for x in val if x)
        elif isinstance(val, str) and val:
            gen_tokens.append(normalize_token(val))

    for tok in gen_tokens:
        if "consolegen9" in tok or "gen9" in tok or "series" in tok:
            consoles.add("XS")
        if "consolegen8" in tok or "gen8" in tok or "xboxone" in tok:
            consoles.add("One")
        if "consolegen7" in tok or "gen7" in tok or "360" in tok:
            consoles.add("360")
        if "consolegen6" in tok or "gen6" in tok or "xboxoriginal" in tok or "originalxbox" in tok:
            consoles.add("OG")

    if attrs & {"consolegen9optimized", "consolegen9", "xboxseriesx", "xboxseriesxs", "xboxseries"}:
        consoles.add("XS")
    if attrs & {"consolegen8", "xboxone", "xboxonexenhanced", "xboxonesenhanced"}:
        consoles.add("One")
    if attrs & {"consolegen7", "xbox360", "backcompat360"}:
        consoles.add("360")
    if attrs & {"consolegen6", "xboxoriginal", "originalxbox", "ogxbox"}:
        consoles.add("OG")

    product_type_tok = normalize_token(product.get("ProductType") or props.get("ProductType"))
    if "xbox360" in product_type_tok:
        consoles.add("360")
    if "xboxoriginal" in product_type_tok or "originalxbox" in product_type_tok:
        consoles.add("OG")

    for alt in product.get("AlternateIds") or []:
        if not isinstance(alt, dict):
            continue
        id_type = normalize_token(alt.get("IdType"))
        if "xbox360" in id_type:
            consoles.add("360")
        if "xboxoriginal" in id_type or "originalxbox" in id_type:
            consoles.add("OG")

    # ПК / Консоль / ПК и Консоль
    active_platforms = purchase_platforms or any_platforms
    has_console = (
        "windows.xbox" in active_platforms
        or "windows.xbox" in pkg_platforms
        or bool(consoles)
        or is_xpa
    )
    has_pc = (
        "windows.desktop" in active_platforms
        or "windows.desktop" in pkg_platforms
        or is_xpa
    )
    if not has_pc and not has_console:
        if "windows.universal" in active_platforms or "windows.universal" in pkg_platforms:
            has_pc = True

    return {
        "playAnywhere": is_xpa,
        "consoles": [c for c in CONSOLE_ORDER if c in consoles],
        "hasPc": has_pc,
        "hasConsole": has_console,
        "_debug_gen": props.get("XboxConsoleGenCompatible"),
        "_debug_opt": props.get("XboxConsoleGenOptimized"),
        "_debug_attrs": sorted(list(attrs))[:8],
    }


def merge_platform_meta(entry, pm):
    if pm.get("playAnywhere"):
        entry["playAnywhere"] = True
    merged_consoles = set(entry.get("consoles") or []) | set(pm.get("consoles") or [])
    entry["consoles"] = [c for c in CONSOLE_ORDER if c in merged_consoles]
    if pm.get("hasPc") or entry.get("playAnywhere"):
        entry["_hasPc"] = True
    if pm.get("hasConsole") or entry.get("consoles") or entry.get("playAnywhere"):
        entry["_hasConsole"] = True


def fetch_english_metadata(big_ids):
    meta = {}
    samples = []
    for i in range(0, len(big_ids), BATCH_SIZE):
        chunk = big_ids[i:i + BATCH_SIZE]
        batch, _ = fetch_products_batch(chunk, "US", "en-US")
        for pid, prod in batch.items():
            loc = (prod.get("LocalizedProperties") or [{}])[0]
            props = prod.get("Properties") or {}
            card_img, banner_img = extract_images(prod)
            pm = extract_platform_meta(prod)
            meta[pid] = {
                "name": str(loc.get("ProductTitle") or "").strip(),
                "category": str(props.get("Category") or "").strip(),
                "image": card_img,
                "banner": banner_img,
                "playAnywhere": pm["playAnywhere"],
                "consoles": pm["consoles"],
                "_hasPc": pm["hasPc"],
                "_hasConsole": pm["hasConsole"],
            }
            if len(samples) < 2:
                samples.append((pid, meta[pid]["name"], pm))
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
            pm = extract_platform_meta(prod)
            prev = meta.get(pid, {
                "name": "",
                "category": "",
                "image": "",
                "banner": "",
                "playAnywhere": False,
                "consoles": [],
                "_hasPc": False,
                "_hasConsole": False,
            })
            prev["name"] = prev["name"] or str(loc.get("ProductTitle") or "").strip()
            prev["category"] = prev["category"] or str(props.get("Category") or "").strip()
            prev["image"] = prev["image"] or card_img
            prev["banner"] = prev["banner"] or banner_img
            merge_platform_meta(prev, pm)
            meta[pid] = prev
        time.sleep(REQUEST_DELAY)

    for pid, name, pm in samples:
        print(
            f"  [SAMPLE] {pid} | {name} | XPA={pm['playAnywhere']} | "
            f"consoles={pm['consoles']} | gen={pm['_debug_gen']} | opt={pm['_debug_opt']} | attrs={pm['_debug_attrs']}"
        )

    return meta


def update_history_file(games_out, now_dt):
    now_utc = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    today_str = now_dt.strftime("%Y-%m-%d")

    existed = os.path.exists(HISTORY_FILE)
    prev_hist = load_json_file(HISTORY_FILE, {})
    if not isinstance(prev_hist, dict):
        prev_hist = {}

    hist_games = prev_hist.get("games")
    if not isinstance(hist_games, dict):
        hist_games = {}

    started_at = prev_hist.get("started_at") or now_utc
    new_points = 0

    for bid, ginfo in games_out.items():
        prices = ginfo.get("prices") or {}
        if not prices:
            continue
        game_hist = hist_games.get(bid)
        if not isinstance(game_hist, dict):
            game_hist = {}
            hist_games[bid] = game_hist

        for region_code, offer in prices.items():
            try:
                price = round(float(offer["price"]), 2)
                msrp = round(float(offer["msrp"]), 2)
            except (KeyError, TypeError, ValueError):
                continue
            if price <= 0:
                continue

            points = game_hist.get(region_code)
            if not isinstance(points, list):
                points = []
                game_hist[region_code] = points

            if not points:
                points.append([today_str, price, msrp])
                new_points += 1
            else:
                last = points[-1]
                last_price = float(last[1])
                last_msrp = float(last[2])
                if abs(last_price - price) > 0.001 or abs(last_msrp - msrp) > 0.001:
                    if last[0] == today_str:
                        points[-1] = [today_str, price, msrp]
                    else:
                        points.append([today_str, price, msrp])
                        if len(points) > MAX_HISTORY_POINTS:
                            del points[:-MAX_HISTORY_POINTS]
                    new_points += 1

    if not existed or new_points > 0:
        history_out = {
            "started_at": started_at,
            "updated_at": now_utc,
            "games": hist_games,
        }
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history_out, f, ensure_ascii=False, separators=(",", ":"))
        h_size = os.path.getsize(HISTORY_FILE) / 1024
        print(f"История обновлена: {HISTORY_FILE} ({h_size:.1f} KB) | новых/обновлённых точек: {new_points}")
    else:
        print(f"История без изменений: {HISTORY_FILE} (цены не менялись)")


def main():
    now_dt = datetime.now(timezone.utc)
    now_utc = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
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
            "playAnywhere": bool(em.get("playAnywhere")),
            "consoles": list(em.get("consoles") or []),
            "_hasPc": bool(em.get("_hasPc")),
            "_hasConsole": bool(em.get("_hasConsole")),
            "prices": {},
        }

    region_counts = {}
    end_date_counts = {}

    for region_code, market, lang, default_curr in REGIONS:
        if region_code == "UA":
            # Для Украины запрашиваем цены только у игр Xbox Play Anywhere
            target_ids = [bid for bid in big_ids if games_out[bid]["playAnywhere"]]
            if not target_ids:
                region_counts["UA"] = 0
                end_date_counts["UA"] = 0
                print("  UA: игр Xbox Play Anywhere пока 0 (запрос пропущен)")
                continue
        else:
            target_ids = big_ids

        found = 0
        with_end = 0
        for i in range(0, len(target_ids), BATCH_SIZE):
            chunk = target_ids[i:i + BATCH_SIZE]
            batch, ok = fetch_products_batch(chunk, market, lang)
            time.sleep(REQUEST_DELAY)
            for bid in chunk:
                if not ok:
                    prev_entry = ((prev_games.get(bid) or {}).get("prices") or {}).get(region_code)
                    if prev_entry:
                        games_out[bid]["prices"][region_code] = prev_entry
                        found += 1
                        if prev_entry.get("end"):
                            with_end += 1
                    continue
                prod = batch.get(bid)
                if not prod:
                    continue
                if region_code in ("PL", "TR", "KR", "JP"):
                    merge_platform_meta(games_out[bid], extract_platform_meta(prod))
                offer = extract_best_offer(prod, default_curr, now_dt)
                if offer:
                    games_out[bid]["prices"][region_code] = offer
                    found += 1
                    if offer.get("end"):
                        with_end += 1
                if region_code == "PL" and (not games_out[bid]["image"] or not games_out[bid]["banner"]):
                    c_img, b_img = extract_images(prod)
                    games_out[bid]["image"] = games_out[bid]["image"] or c_img
                    games_out[bid]["banner"] = games_out[bid]["banner"] or b_img
        region_counts[region_code] = found
        end_date_counts[region_code] = with_end
        print(f"  {region_code}: получено цен {found}/{len(target_ids)} (с датой окончания скидки: {with_end})")

    # Сводим внутренние флаги в поле platforms: "both" | "pc" | "console" | ""
    plat_stats = {"both": 0, "pc": 0, "console": 0, "none": 0}
    console_stats = {c: 0 for c in CONSOLE_ORDER}
    xpa_count = 0

    for g in games_out.values():
        has_pc = bool(g.pop("_hasPc", False))
        has_console = bool(g.pop("_hasConsole", False))
        if g["playAnywhere"]:
            xpa_count += 1
            has_pc = True
            has_console = True
        if g["consoles"]:
            has_console = True
            for c in g["consoles"]:
                if c in console_stats:
                    console_stats[c] += 1

        if has_pc and has_console:
            g["platforms"] = "both"
            plat_stats["both"] += 1
        elif has_pc:
            g["platforms"] = "pc"
            plat_stats["pc"] += 1
        elif has_console:
            g["platforms"] = "console"
            plat_stats["console"] += 1
        else:
            g["platforms"] = ""
            plat_stats["none"] += 1

    output = {
        "updated_at": now_utc,
        "rates": rates,
        "games": games_out,
    }
    with open(PRICES_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, separators=(",", ":"))

    update_history_file(games_out, now_dt)

    size_kb = os.path.getsize(PRICES_FILE) / 1024
    with_img = sum(1 for g in games_out.values() if g["image"])
    print(f"\nСовместимость: XPA={xpa_count} | консоли={console_stats} | платформы={plat_stats}")
    print(f"Готово: {PRICES_FILE} ({size_kb:.1f} KB) | игр: {len(games_out)} | с обложками: {with_img} | цены: {region_counts} | даты скидок: {end_date_counts}")


if __name__ == "__main__":
    main()
