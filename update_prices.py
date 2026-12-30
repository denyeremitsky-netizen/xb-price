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
REQUEST_DELAY = 0.15
MAX_HISTORY_POINTS = 120
MAX_HIDDEN_BUNDLE_EXPAND = 400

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

CARD_IMAGE_PRIORITY = ("Poster", "BoxArt", "FeaturePromotionalSquareArt")
BANNER_IMAGE_PRIORITY = ("TitledHeroArt", "SuperHeroArt", "Screenshot", "Poster", "BoxArt")

BIG_ID_RE = re.compile(r"^[A-Z0-9]{12}$")

FALLBACK_GAMES = [
    {"bigId": "9NKX70BBCDRN", "name": "Forza Horizon 5 Standard Edition", "image": "", "banner": "", "gamePass": True, "category": "Racing & flying"},
    {"bigId": "9P3J32CTXLRZ", "name": "ELDEN RING", "image": "", "banner": "", "gamePass": False, "category": "Action & adventure"},
    {"bigId": "BX3M8L83BBRW", "name": "Cyberpunk 2077", "image": "", "banner": "", "gamePass": False, "category": "Role playing"},
]

BUNDLE_TITLE_RE = re.compile(
    r"\b(trilogy|anthology|double pack|triple pack|playoff bundle|franchise bundle|"
    r"saga bundle|collection)\b",
    re.IGNORECASE,
)

PLATFORM_SUFFIX_RE = re.compile(
    r"\s*(?:"
    r"\((?:for\s+)?(?:xbox(?:\s+one|\s+series\s+x\|s|\s+360|\s+one\s*&\s*xbox\s+series\s+x\|s)?|windows(?:\s+10|\s+11)?|pc)\)"
    r"|[-–—:]?\s*\bfor\s+(?:pc|windows(?:\s+10|\s+11)?|xbox(?:\s+one|\s+series\s+x\|s|\s+360)?)\b"
    r"|[-–—:]?\s*\bxbox\s+one\s*(?:&|and|/)\s*xbox\s+series\s+x\|s\b"
    r"|[-–—:]?\s*\bxbox\s+series\s+x\|s(?:\s+edition)?\b"
    r"|[-–—:]?\s*\bxbox\s+one(?:\s+edition)?\b"
    r")\s*$",
    re.IGNORECASE,
)

EDITION_RULES = [
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)premium\s+deluxe\s+edition$", re.I), "Premium Deluxe"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)digital\s+deluxe\s+edition$", re.I), "Digital Deluxe"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)deluxe\s+collection$", re.I), "Deluxe"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)deluxe\s+edition$", re.I), "Deluxe"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)ultimate\s+survivor\s+edition$", re.I), "Ultimate"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)ultimate\s+collection$", re.I), "Ultimate"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)ultimate\s+edition$", re.I), "Ultimate"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)premium\s+edition$", re.I), "Premium"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)gold\s+edition$", re.I), "Gold"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)standard\s+edition$", re.I), "Standard"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)complete\s+edition$", re.I), "Complete"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)game\s+of\s+the\s+year\s+edition$", re.I), "GOTY"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)goty\s+edition$", re.I), "GOTY"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)definitive\s+edition$", re.I), "Definitive"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)anniversary\s+edition$", re.I), "Anniversary"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)enhanced\s+edition$", re.I), "Enhanced"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)reloaded\s+edition$", re.I), "Reloaded"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)vault\s+edition$", re.I), "Vault"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)collector'?s\s+edition$", re.I), "Collector's"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)legacy\s+edition$", re.I), "Legacy"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)director'?s\s+cut$", re.I), "Director's Cut"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)cross-gen\s+(?:bundle|edition)$", re.I), "Cross-Gen"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)launch\s+edition$", re.I), "Launch"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)remastered$", re.I), "Remastered"),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)(202\d\s+edition)$", re.I), None),
    (re.compile(r"(?:\s*[-–—:]\s*|\s+)base\s+game$", re.I), "Standard"),
    (re.compile(r"\s*[-–—:]\s+(standard|deluxe|ultimate|premium|gold)$", re.I), None),
]


def clean_display_title(raw_title):
    s = re.sub(r"[®™©]", "", str(raw_title or ""))
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip()


def slugify(text):
    s = re.sub(r"[®™©]", "", str(text or ""))
    s = re.sub(r"(?<=\b[A-Za-z])\.(?=[A-Za-z]\b)", "", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return s or "game"


def classify_title(raw_title):
    cleaned = clean_display_title(raw_title)
    cleaned = re.sub(r"\s*\(game preview\)\s*$", "", cleaned, flags=re.I).strip()
    for _ in range(3):
        stripped = PLATFORM_SUFFIX_RE.sub("", cleaned).strip(" -:")
        if stripped == cleaned or not stripped:
            break
        cleaned = stripped

    base, edition, matched_edition = cleaned, "", False
    for pat, label in EDITION_RULES:
        m = pat.search(base)
        if m:
            candidate = base[:m.start()].strip(" -:")
            if len(candidate) >= 2:
                base = candidate
                edition = label if label is not None else m.group(1).strip().title()
                matched_edition = True
                break

    is_bundle = bool(BUNDLE_TITLE_RE.search(cleaned)) and not (
        matched_edition and "deluxe" in edition.lower()
    )
    if is_bundle:
        return {"group": slugify(cleaned), "groupTitle": cleaned, "edition": "", "isBundle": True}
    return {"group": slugify(base), "groupTitle": base, "edition": edition or "Standard", "isBundle": False}


def fetch_json(url, timeout=25, retries=2):
    last_err = ""
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", errors="replace")), None
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(0.8 * (attempt + 1))
                continue
            return None, last_err
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(0.8 * (attempt + 1))
                continue
    return None, last_err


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
    data, err = fetch_json("https://open.er-api.com/v6/latest/USD", timeout=15, retries=1)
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
    data, err = fetch_json(url, timeout=25, retries=2)
    if err or not isinstance(data, dict):
        print(f"  [ERROR] {market}/{lang} batch ({len(big_ids)}): {err or 'empty'}")
        return {}, False

    out = {}
    for prod in data.get("Products") or []:
        pid = str(prod.get("ProductId") or "").strip().upper()
        if pid:
            out[pid] = prod
    return out, True


def parse_store_date(raw_val):
    if not raw_val:
        return None
    try:
        clean = re.sub(r"\.\d+", "", str(raw_val).strip()).replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt = dt.astimezone(timezone.utc)
    except Exception:
        return None
    if dt.year < 1980 or dt.year >= 2090:
        return None
    return dt


def parse_sale_end(raw_end, now_dt):
    dt = parse_store_date(raw_end)
    if not dt or dt <= now_dt or dt > now_dt + timedelta(days=400):
        return None
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def extract_best_offer(product, default_currency, now_dt):
    best = None
    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        for av in sku_block.get("Availabilities") or []:
            actions = av.get("Actions") or []
            if "Purchase" not in actions and "PreOrder" not in actions:
                continue
            price_info = (av.get("OrderManagementData") or {}).get("Price") or {}
            try:
                list_price = float(price_info.get("ListPrice") or 0)
                msrp = float(price_info.get("MSRP") or 0)
            except (TypeError, ValueError):
                continue
            currency = price_info.get("CurrencyCode") or default_currency
            if list_price > 0:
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


def extract_bundle_links(product):
    includes = set()
    included_in = set()
    if not product:
        return includes, included_in
    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        sku_props = (sku_block.get("Sku") or {}).get("Properties") or {}
        for b in sku_props.get("BundledSkus") or []:
            if not isinstance(b, dict):
                continue
            bid = str(b.get("BigId") or "").strip().upper()
            if BIG_ID_RE.match(bid):
                includes.add(bid)
    for mp in product.get("MarketProperties") or []:
        if not isinstance(mp, dict):
            continue
        for rel in mp.get("RelatedProducts") or []:
            if not isinstance(rel, dict):
                continue
            rid = str(rel.get("RelatedProductId") or "").strip().upper()
            rtype = str(rel.get("RelationshipType") or "").strip().lower()
            if BIG_ID_RE.match(rid) and rtype == "includedwith":
                included_in.add(rid)
    return includes, included_in


def extract_preorder_meta(product, now_dt):
    if not product:
        return False, ""

    props = product.get("Properties") or {}
    main_release_dt = parse_store_date(props.get("OriginalReleaseDate") or props.get("ReleaseDate"))
    main_already_released = bool(main_release_dt and main_release_dt <= now_dt)

    has_active_purchase = False
    has_active_preorder = False
    active_preorder_dates = []
    future_release_dates = []

    if main_release_dt and main_release_dt > now_dt + timedelta(hours=1) and main_release_dt < now_dt + timedelta(days=1500):
        future_release_dates.append(main_release_dt)

    for mp in product.get("MarketProperties") or []:
        if not isinstance(mp, dict):
            continue
        dt = parse_store_date(mp.get("PreOrderReleaseDate"))
        if dt and dt > now_dt + timedelta(hours=1) and dt < now_dt + timedelta(days=1500):
            active_preorder_dates.append(dt)
        dt = parse_store_date(mp.get("OriginalReleaseDate") or mp.get("FirstAvailableDate"))
        if dt and dt > now_dt + timedelta(hours=1) and dt < now_dt + timedelta(days=1500):
            future_release_dates.append(dt)

    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        sku = sku_block.get("Sku") or {}
        sku_props = sku.get("Properties") or {}
        sku_is_preorder = sku_props.get("IsPreOrder") is True
        sku_pre_dt = parse_store_date(sku_props.get("PreOrderReleaseDate"))

        sku_has_active_preorder = False
        for av in sku_block.get("Availabilities") or []:
            actions = set(av.get("Actions") or [])
            cond = av.get("Conditions") or {}
            start_dt = parse_store_date(cond.get("StartDate"))
            end_dt = parse_store_date(cond.get("EndDate"))
            if start_dt and start_dt > now_dt + timedelta(days=1):
                continue
            if end_dt and end_dt < now_dt:
                continue

            av_props = av.get("Properties") or {}
            is_pre_av = "PreOrder" in actions or av_props.get("IsPreOrder") is True
            is_buy_av = "Purchase" in actions and not is_pre_av

            if is_buy_av:
                has_active_purchase = True
            if is_pre_av:
                sku_has_active_preorder = True
                has_active_preorder = True
                dt = parse_store_date(av_props.get("PreOrderReleaseDate"))
                if dt and dt > now_dt + timedelta(hours=1) and dt < now_dt + timedelta(days=1500):
                    active_preorder_dates.append(dt)

        if sku_has_active_preorder and sku_pre_dt:
            if sku_pre_dt > now_dt + timedelta(hours=1) and sku_pre_dt < now_dt + timedelta(days=1500):
                active_preorder_dates.append(sku_pre_dt)

        # Игнорируем устаревший флаг IsPreOrder на неактивных/архивных SKU
        if sku_has_active_preorder or (sku_is_preorder and not has_active_purchase and not main_already_released):
            for smp in sku.get("MarketProperties") or []:
                if not isinstance(smp, dict):
                    continue
                dt = parse_store_date(smp.get("PreOrderReleaseDate"))
                if dt and dt > now_dt + timedelta(hours=1) and dt < now_dt + timedelta(days=1500):
                    active_preorder_dates.append(dt)

    # Если у игры уже есть обычная покупка (Purchase) — она вышла, это не предзаказ
    if has_active_purchase:
        return False, ""

    # Если основной релиз уже прошёл, верим только явному активному PreOrder с будущей датой
    if main_already_released:
        if has_active_preorder and active_preorder_dates:
            return True, sorted(active_preorder_dates)[0].strftime("%Y-%m-%d")
        return False, ""

    future_pre = sorted(active_preorder_dates)
    future_rel = sorted(future_release_dates)

    if future_pre:
        return True, future_pre[0].strftime("%Y-%m-%d")
    if has_active_preorder and future_rel:
        return True, future_rel[0].strftime("%Y-%m-%d")
    if future_rel and not has_active_purchase:
        return True, future_rel[0].strftime("%Y-%m-%d")
    return False, ""


def extract_images(product):
    loc = (product.get("LocalizedProperties") or [{}])[0]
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

    card_img = next((by_purpose[p][1] for p in CARD_IMAGE_PRIORITY if p in by_purpose), "")
    banner_img = next((by_purpose[p][1] for p in BANNER_IMAGE_PRIORITY if p in by_purpose), "")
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

    install_platforms = set()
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
            actions = set(av.get("Actions") or [])
            allowed = ((av.get("Conditions") or {}).get("ClientConditions") or {}).get("AllowedPlatforms") or []
            is_install = bool(actions & {"Install", "Launch", "Fulfill"})
            is_purchase = "Purchase" in actions or "PreOrder" in actions
            for plat in allowed:
                if isinstance(plat, dict) and plat.get("PlatformName"):
                    pname = str(plat["PlatformName"]).strip().lower()
                    any_platforms.add(pname)
                    if is_install:
                        install_platforms.add(pname)
                    if is_purchase:
                        purchase_platforms.add(pname)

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
        if isinstance(alt, dict):
            id_type = normalize_token(alt.get("IdType"))
            if "xbox360" in id_type:
                consoles.add("360")
            if "xboxoriginal" in id_type or "originalxbox" in id_type:
                consoles.add("OG")

    return {
        "playAnywhere": is_xpa,
        "consoles": [c for c in CONSOLE_ORDER if c in consoles],
        "pkgPlatforms": pkg_platforms,
        "installPlatforms": install_platforms,
        "purchasePlatforms": purchase_platforms,
        "anyPlatforms": any_platforms,
        "productKind": str(product.get("ProductKind") or ""),
    }


def merge_platform_meta(entry, pm):
    if pm.get("playAnywhere"):
        entry["playAnywhere"] = True
    merged_consoles = set(entry.get("consoles") or []) | set(pm.get("consoles") or [])
    entry["consoles"] = [c for c in CONSOLE_ORDER if c in merged_consoles]
    entry["_pkgPlatforms"].update(pm.get("pkgPlatforms") or set())
    entry["_installPlatforms"].update(pm.get("installPlatforms") or set())
    entry["_purchasePlatforms"].update(pm.get("purchasePlatforms") or set())
    entry["_anyPlatforms"].update(pm.get("anyPlatforms") or set())
    if not entry.get("_productKind") and pm.get("productKind"):
        entry["_productKind"] = pm["productKind"]


def resolve_platforms_flag(entry):
    if entry["playAnywhere"]:
        return "both"
    pkg = entry.get("_pkgPlatforms") or set()
    inst = entry.get("_installPlatforms") or set()
    purch = entry.get("_purchasePlatforms") or set()
    any_p = entry.get("_anyPlatforms") or set()
    consoles = entry.get("consoles") or []

    if pkg or inst:
        has_pc = bool(pkg & {"windows.desktop", "windows.universal"}) or ("windows.desktop" in inst)
        has_console = ("windows.xbox" in pkg) or ("windows.xbox" in inst) or bool(consoles)
    else:
        active = purch or any_p
        has_console = ("windows.xbox" in active) or bool(consoles)
        has_pc = ("windows.desktop" in active) and not consoles

    if has_pc and has_console:
        return "both"
    if has_pc:
        return "pc"
    if has_console:
        return "console"
    return ""


def fetch_english_metadata(big_ids, now_dt):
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
            inc, inc_in = extract_bundle_links(prod)
            is_pre, rel_dt = extract_preorder_meta(prod, now_dt)
            meta[pid] = {
                "name": str(loc.get("ProductTitle") or "").strip(),
                "category": str(props.get("Category") or "").strip(),
                "image": card_img,
                "banner": banner_img,
                "playAnywhere": pm["playAnywhere"],
                "consoles": pm["consoles"],
                "_pkgPlatforms": set(pm["pkgPlatforms"]),
                "_installPlatforms": set(pm["installPlatforms"]),
                "_purchasePlatforms": set(pm["purchasePlatforms"]),
                "_anyPlatforms": set(pm["anyPlatforms"]),
                "_productKind": pm["productKind"],
                "_rawIncludes": set(inc),
                "_rawIncludedIn": set(inc_in),
                "_preorder": is_pre,
                "_releaseDate": rel_dt,
            }
            if len(samples) < 3:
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
            inc, inc_in = extract_bundle_links(prod)
            is_pre, rel_dt = extract_preorder_meta(prod, now_dt)
            prev = meta.get(pid, {
                "name": "",
                "category": "",
                "image": "",
                "banner": "",
                "playAnywhere": False,
                "consoles": [],
                "_pkgPlatforms": set(),
                "_installPlatforms": set(),
                "_purchasePlatforms": set(),
                "_anyPlatforms": set(),
                "_productKind": "",
                "_rawIncludes": set(),
                "_rawIncludedIn": set(),
                "_preorder": False,
                "_releaseDate": "",
            })
            prev["name"] = prev["name"] or str(loc.get("ProductTitle") or "").strip()
            prev["category"] = prev["category"] or str(props.get("Category") or "").strip()
            prev["image"] = prev["image"] or card_img
            prev["banner"] = prev["banner"] or banner_img
            prev["_rawIncludes"].update(inc)
            prev["_rawIncludedIn"].update(inc_in)
            if is_pre:
                prev["_preorder"] = True
            if rel_dt and not prev["_releaseDate"]:
                prev["_releaseDate"] = rel_dt
            merge_platform_meta(prev, pm)
            meta[pid] = prev
        time.sleep(REQUEST_DELAY)

    for pid, name, pm in samples:
        print(
            f"  [SAMPLE] {pid} | {name} | kind={pm['productKind']} | XPA={pm['playAnywhere']} | "
            f"consoles={pm['consoles']} | pkg={sorted(pm['pkgPlatforms'])} | "
            f"inst={sorted(pm['installPlatforms'])} | purch={sorted(pm['purchasePlatforms'])}"
        )
    return meta


def resolve_bundle_relationships(games_out):
    # Собираем промежуточные бандлы (1-hop expansion) только для edition/bundle
    catalog_ids = set(games_out.keys())
    hidden_bundle_ids = set()
    for bid, g in games_out.items():
        if g["type"] in ("edition", "bundle"):
            for child in g["_rawIncludes"]:
                if child not in catalog_ids:
                    hidden_bundle_ids.add(child)

    hidden_children_map = {}
    if 0 < len(hidden_bundle_ids) <= MAX_HIDDEN_BUNDLE_EXPAND:
        hidden_list = sorted(hidden_bundle_ids)
        print(f"Проверка состава вложенных бандлов (1-hop): {len(hidden_list)} ID...")
        for i in range(0, len(hidden_list), BATCH_SIZE):
            chunk = hidden_list[i:i + BATCH_SIZE]
            batch, _ = fetch_products_batch(chunk, "US", "en-US")
            for pid, prod in batch.items():
                inc, _ = extract_bundle_links(prod)
                if inc:
                    hidden_children_map[pid] = inc
            time.sleep(REQUEST_DELAY)
    elif len(hidden_bundle_ids) > MAX_HIDDEN_BUNDLE_EXPAND:
        print(f"  [INFO] Пропущен 1-hop обход вложенных бандлов: {len(hidden_bundle_ids)} > {MAX_HIDDEN_BUNDLE_EXPAND}")

    includes_final = {bid: set() for bid in games_out}
    included_in_final = {bid: set() for bid in games_out}

    for bid, g in games_out.items():
        # Прямой + 1-hop состав бандла (из BundledSkus)
        expanded = set(g["_rawIncludes"])
        if g["type"] in ("edition", "bundle"):
            for child in list(expanded):
                expanded.update(hidden_children_map.get(child, set()))
        for child_id in expanded:
            if child_id == bid or child_id not in games_out:
                continue
            if games_out[child_id]["type"] == "dlc":
                includes_final[bid].add(child_id)
                included_in_final[child_id].add(bid)

        # Обратная связь из RelatedProducts (только явный IncludedWith)
        if g["type"] == "dlc":
            for parent_id in g["_rawIncludedIn"]:
                if parent_id == bid or parent_id not in games_out:
                    continue
                parent = games_out[parent_id]
                if parent["type"] in ("edition", "bundle") or (
                    parent["type"] == "game" and parent["group"] == g["group"]
                ):
                    included_in_final[bid].add(parent_id)
                    includes_final[parent_id].add(bid)

    linked_editions = 0
    linked_dlcs = 0
    for bid, g in games_out.items():
        inc_list = sorted(includes_final[bid])
        inc_in_list = sorted(included_in_final[bid])
        if inc_list:
            g["includes"] = inc_list
            linked_editions += 1
        if inc_in_list:
            g["includedIn"] = inc_in_list
            linked_dlcs += 1

    return linked_editions, linked_dlcs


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
        game_hist = hist_games.setdefault(bid, {})
        for region_code, offer in prices.items():
            try:
                price = round(float(offer["price"]), 2)
                msrp = round(float(offer["msrp"]), 2)
            except (KeyError, TypeError, ValueError):
                continue
            if price <= 0:
                continue

            points = game_hist.setdefault(region_code, [])
            if not points:
                points.append([today_str, price, msrp])
                new_points += 1
            else:
                last = points[-1]
                if abs(float(last[1]) - price) > 0.001 or abs(float(last[2]) - msrp) > 0.001:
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
    print(f"Позиций в каталоге: {len(big_ids)}")

    rates = fetch_fx_rates(prev_rates)
    print(f"Курсы валют ({rates['source']}): {rates['values']}")

    en_meta = fetch_english_metadata(big_ids, now_dt)

    games_out = {}
    parent_map = {}
    for g in catalog:
        bid = str(g["bigId"]).strip().upper()
        em = en_meta.get(bid, {})
        name = em.get("name") or g.get("name") or bid
        cls = classify_title(name)
        g_type = str(g.get("type") or "").strip().lower()
        if not g_type:
            if em.get("_productKind") == "Durable":
                g_type = "dlc"
            elif cls["isBundle"]:
                g_type = "bundle"
            else:
                g_type = "game"

        parent_bid = str(g.get("parentBigId") or "").strip().upper()
        if parent_bid:
            parent_map[bid] = parent_bid

        entry = {
            "name": name,
            "image": em.get("image") or g.get("image") or "",
            "banner": em.get("banner") or g.get("banner") or em.get("image") or "",
            "gamePass": bool(g.get("gamePass")),
            "category": em.get("category") or g.get("category") or "",
            "type": g_type,
            "group": str(g.get("group") or cls["group"]),
            "groupTitle": str(g.get("groupTitle") or cls["groupTitle"]),
            "edition": str(g.get("edition") if g.get("edition") is not None else cls["edition"]),
            "playAnywhere": bool(em.get("playAnywhere")),
            "consoles": list(em.get("consoles") or []),
            "_pkgPlatforms": set(em.get("_pkgPlatforms") or set()),
            "_installPlatforms": set(em.get("_installPlatforms") or set()),
            "_purchasePlatforms": set(em.get("_purchasePlatforms") or set()),
            "_anyPlatforms": set(em.get("_anyPlatforms") or set()),
            "_productKind": em.get("_productKind") or "",
            "_rawIncludes": set(em.get("_rawIncludes") or set()),
            "_rawIncludedIn": set(em.get("_rawIncludedIn") or set()),
            "_preorder": bool(em.get("_preorder")),
            "_releaseDate": str(em.get("_releaseDate") or ""),
            "_plPreorder": False,
            "_plReleaseDate": "",
            "prices": {},
        }
        if parent_bid and g_type in ("dlc", "edition"):
            entry["parentBigId"] = parent_bid
        games_out[bid] = entry

    region_counts = {}
    end_date_counts = {}

    for region_code, market, lang, default_curr in REGIONS:
        if region_code == "UA":
            target_ids = [
                bid for bid in big_ids
                if games_out[bid]["playAnywhere"]
                or (bid in parent_map and games_out.get(parent_map[bid], {}).get("playAnywhere"))
            ]
            if not target_ids:
                region_counts["UA"] = 0
                end_date_counts["UA"] = 0
                print("  UA: позиций Xbox Play Anywhere пока 0 (запрос пропущен)")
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
                    inc, inc_in = extract_bundle_links(prod)
                    games_out[bid]["_rawIncludes"].update(inc)
                    games_out[bid]["_rawIncludedIn"].update(inc_in)
                    if region_code == "PL":
                        is_pre, rel_dt = extract_preorder_meta(prod, now_dt)
                        if is_pre:
                            games_out[bid]["_plPreorder"] = True
                        if rel_dt:
                            games_out[bid]["_plReleaseDate"] = rel_dt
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

    # Состав бандлов (includes / includedIn)
    linked_editions, linked_dlcs = resolve_bundle_relationships(games_out)

    plat_stats = {"both": 0, "pc": 0, "console": 0, "none": 0}
    type_stats = {"game": 0, "edition": 0, "bundle": 0, "dlc": 0}
    console_stats = {c: 0 for c in CONSOLE_ORDER}
    xpa_count = 0
    preorder_count = 0
    release_date_count = 0

    for g in games_out.values():
        g["platforms"] = resolve_platforms_flag(g)

        is_pre = bool(g.get("_plPreorder") or g.get("_preorder"))
        rel_dt = g.get("_plReleaseDate") or g.get("_releaseDate") or ""
        if is_pre:
            g["preorder"] = True
            preorder_count += 1
            if rel_dt:
                g["releaseDate"] = rel_dt
                release_date_count += 1

        for key in (
            "_pkgPlatforms",
            "_installPlatforms",
            "_purchasePlatforms",
            "_anyPlatforms",
            "_productKind",
            "_rawIncludes",
            "_rawIncludedIn",
            "_preorder",
            "_releaseDate",
            "_plPreorder",
            "_plReleaseDate",
        ):
            g.pop(key, None)

        if g["playAnywhere"]:
            xpa_count += 1
        for c in g["consoles"]:
            if c in console_stats:
                console_stats[c] += 1
        plat_stats[g["platforms"] or "none"] += 1
        if g["type"] in type_stats:
            type_stats[g["type"]] += 1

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
    print(f"\nТипы: {type_stats}")
    print(
        f"Совместимость: XPA={xpa_count} | консоли={console_stats} | платформы={plat_stats} | "
        f"предзаказов={preorder_count} (с датой релиза: {release_date_count})"
    )
    print(f"Состав бандлов: изданий с includes={linked_editions} | DLC с includedIn={linked_dlcs}")
    print(
        f"Готово: {PRICES_FILE} ({size_kb:.1f} KB) | позиций: {len(games_out)} | "
        f"с обложками: {with_img} | цены: {region_counts} | даты скидок: {end_date_counts}"
    )


if __name__ == "__main__":
    main()
