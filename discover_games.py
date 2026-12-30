import json
import os
import re
import time
import urllib.error
import urllib.parse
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
MAX_BASE_GAMES = 200
MAX_EDITIONS_PER_GROUP = 4
MAX_DLC_PER_GROUP = 5
MAX_TOTAL_DLC = 250
AUTO_SEARCH_PINNED_EDITIONS = True

BATCH_SIZE = 20
REQUEST_DELAY = 0.2

# Пороги качества по UsageData (AllTime / 30Days / 7Days, приоритет у US)
MIN_RATING_COUNT_BEST = 50
MIN_AVG_RATING_BEST = 3.7
MIN_RATING_COUNT_GENERAL = 80
MIN_AVG_RATING_GENERAL = 3.3
MIN_RATING_COUNT_FALLBACK = 150
MIN_AVG_RATING_FALLBACK = 3.5

# Минимальная ПОЛНАЯ цена (MSRP), чтобы отсеивать скины/мелочёвку, но не терять DLC на скидке
MIN_DLC_PRICES = {
    "PLN": 25.0,
    "USD": 6.0,
    "EUR": 6.0,
    "GBP": 5.0,
    "TRY": 100.0,
    "UAH": 180.0,
    "KRW": 7500.0,
    "JPY": 900.0,
}

# Проверенные ID из текущего games.json (всегда в каталоге, без фильтра по оценкам)
PINNED_BIG_IDS = [
    "9NKX70BBCDRN",  # Forza Horizon 5 Standard Edition
    "9P3J32CTXLRZ",  # ELDEN RING
    "BX3M8L83BBRW",  # Cyberpunk 2077
    "9N2ZDN7NWQKV",  # Red Dead Redemption 2
    "9P8RQH67TTT1",  # Grand Theft Auto V
    "BRQ2SCZCTXF2",  # Grand Theft Auto IV
    "C261457LCNMJ",  # The Witcher 3: Wild Hunt — Remastered
    "9P36PB4N42GW",  # Call of Duty: Modern Warfare 4
    "9N8KMNW6942X",  # Call of Duty: Black Ops 7
    "9NNFX161JGRJ",  # EA SPORTS FC 27 Standard Edition
    "9NB8Z7TGS7LB",  # NBA 2K27 Standard Edition
    "9MVXMVT8ZKWC",  # Minecraft
    "9N4XW3N02MNJ",  # Forza Horizon 6 Premium Edition
    "9PHPXPZ0JQ4T",  # Gears of War: E-Day Premium Edition
    "9PNGDJM7FKZH",  # Halo: Campaign Evolved - Premium Edition
    "9NP1P1WFS0LB",  # Halo Infinite
    "9NPF9F0DCVKS",  # 007 First Light - Standard Edition
    "9NMFWR0NRLZS",  # Resident Evil Requiem
    "9NP9F7WWKRP1",  # FINAL FANTASY VII REBIRTH
    "9MX6HKF5647G",  # Borderlands 4
    "9MW10GX140N1",  # Hogwarts Legacy: Digital Deluxe Edition
    "9NDF1F263RZ4",  # ARC Raiders
    "9NKV34XDW014",  # Palworld
    "9P2FF14JZLL3",  # Battlefield 6
    "9N7J4DKK7V15",  # Microsoft Flight Simulator 2024
    "9MXQ1PFK7NC0",  # Assassin's Creed Black Flag Resynced
    "9PJMHTRC9WKB",  # Onimusha: Way of the Sword
    "9MVWT39J9R2C",  # The Blood of Dawnwalker
    "BPCL0TXCGJ1W",  # Dying Light 2: Stay Human - Reloaded Edition
    "9P2N57MC619K",  # Sea of Thieves: 2026 Edition
    "C3KLDKZBHNCZ",  # Fallout 4
    "BS6WJ2L56B10",  # Fallout 76
    "9MSVPJCHHRPR",  # Avowed Standard Edition
    "9PK087LNGJC5",  # Balatro
    "9NQB2BFDD88X",  # UFC 6
    "9NZCJF5VF1NV",  # Assassin's Creed Mirage
    "9P4NJFH17MRT",  # Assassin's Creed Valhalla
    "9NR13RF1V2WV",  # The Outlast Trials
    "9NG07QJNK38J",  # Among Us
]

# Названия популярных хитов для автопоиска (если ещё не в PINNED_BIG_IDS)
PINNED_TITLES = [
    "Grand Theft Auto VI",
    "S.T.A.L.K.E.R. 2: Heart of Chornobyl",
    "Baldur's Gate 3",
    "Starfield",
    "Diablo IV",
    "DOOM: The Dark Ages",
    "Indiana Jones and the Great Circle",
    "Kingdom Come: Deliverance II",
    "Monster Hunter Wilds",
    "Clair Obscur: Expedition 33",
    "Alan Wake 2",
    "Tekken 8",
    "Hollow Knight: Silksong",
    "Tom Clancy's Ghost Recon Breakpoint",
    "State of Decay 2",
    "It Takes Two",
    "Split Fiction",
]

# Приоритетные списки популярности из Microsoft Store Reco API
RECO_SOURCES = [
    # (метка, tier, list_name, market, device_family, count)
    ("TopPaid US Console", 1, "TopPaid", "US", "Windows.Xbox", 100),
    ("TopPaid PL Console", 1, "TopPaid", "PL", "Windows.Xbox", 100),
    ("MostPlayed US Console", 1, "MostPlayed", "US", "Windows.Xbox", 100),
    ("MostPlayed PL Console", 1, "MostPlayed", "PL", "Windows.Xbox", 80),
    ("TopPaid US PC", 1, "TopPaid", "US", "Windows.Desktop", 60),
    ("BestRated US Console", 2, "BestRated", "US", "Windows.Xbox", 80),
    ("BestRated PL Console", 2, "BestRated", "PL", "Windows.Xbox", 60),
    ("New US Console", 3, "New", "US", "Windows.Xbox", 50),
    ("ComingSoon US Console", 3, "ComingSoon", "US", "Windows.Xbox", 40),
    ("Deal PL Console", 3, "Deal", "PL", "Windows.Xbox", 80),
    ("Deal US Console", 3, "Deal", "US", "Windows.Xbox", 80),
]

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

CARD_IMAGE_PRIORITY = ("Poster", "BoxArt", "FeaturePromotionalSquareArt")
BANNER_IMAGE_PRIORITY = ("TitledHeroArt", "SuperHeroArt", "Screenshot", "Poster", "BoxArt")

BIG_ID_RE = re.compile(r"^[A-Z0-9]{12}$")
STORE_LINK_RE = re.compile(r"/games/store/[^\"'<>\s/?#]+/([A-Za-z0-9]{12})", re.IGNORECASE)
JSON_ID_RE = re.compile(r'"(?:bigId|productId|BigId|ProductId)"\s*:\s*"([A-Za-z0-9]{12})"')

SKIP_BASE_TITLE_RE = re.compile(
    r"\b(soundtrack|ost|artbook|upgrade|season pass|expansion pass|virtual currency|"
    r"starter pack|founder'?s pack|coin pack|points pack|closed beta|open beta|"
    r"public test|server slam|demo|free trial|test server)\b",
    re.IGNORECASE,
)

SKIP_DLC_TITLE_RE = re.compile(
    r"\b(soundtrack|ost|artbook|virtual currency|currency|coins?|points?|credits?|"
    r"bucks|atoms|silver|gold bars?|fc points|cod points|tokens?|voucher|skins?|"
    r"outfits?|costumes?|cosmetics?|emotes?|stickers?|decals?|paint|livery|avatar|"
    r"theme|wallpaper|xp boost|booster|time saver|treasure map|unlock key|"
    r"starter pack|currency pack|bundle of \d+|guide)\b",
    re.IGNORECASE,
)

IMPORTANT_DLC_RE = re.compile(
    r"\b(expansion|story|dlc|season pass|expansion pass|phantom liberty|"
    r"shadow of the erdtree|chapter|episode|campaign|car pass|year \d+ pass|"
    r"upgrade|liberty|blood and wine|hearts of stone|shattered space|vessel of hatred)\b",
    re.IGNORECASE,
)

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

ALLOWED_REL_TYPES = {
    "parent",
    "edition",
    "alternateedition",
    "availableinbundle",
    "sellableby",
    "bundle",
    "bundledwith",
    "upgradesto",
    "includedwith",
    "addon",
    "add-on",
    "downloadablecontent",
    "dlc",
}


def edition_rank(edition_name):
    e = str(edition_name or "").strip().lower()
    if e in ("", "standard"):
        return 0
    if "cross-gen" in e or e == "launch":
        return 1
    if any(k in e for k in ("remastered", "definitive", "enhanced", "anniversary", "reloaded", "director", "legacy")):
        return 2
    if re.match(r"^202\d\s+edition$", e):
        return 2
    if "digital deluxe" in e:
        return 4
    if "deluxe" in e:
        return 3
    if "gold" in e:
        return 5
    if "premium deluxe" in e:
        return 7
    if "premium" in e:
        return 6
    if any(k in e for k in ("complete", "goty", "ultimate")):
        return 8
    return 9


def clean_display_title(raw_title):
    s = re.sub(r"[®™©]", "", str(raw_title or ""))
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def slugify(text):
    s = re.sub(r"[®™©]", "", str(text or ""))
    s = re.sub(r"(?<=\b[A-Za-z])\.(?=[A-Za-z]\b)", "", s)
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s.lower()).strip("-")
    return s or "game"


def normalize_compare(text):
    s = re.sub(r"[®™©]", "", str(text or ""))
    s = re.sub(r"(?<=\b[A-Za-z])\.(?=[A-Za-z]\b)", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def classify_title(raw_title):
    cleaned = clean_display_title(raw_title)
    cleaned = re.sub(r"\s*\(game preview\)\s*$", "", cleaned, flags=re.I).strip()

    for _ in range(3):
        stripped = PLATFORM_SUFFIX_RE.sub("", cleaned).strip(" -:")
        if stripped == cleaned or not stripped:
            break
        cleaned = stripped

    base = cleaned
    edition = ""
    matched_edition = False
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
        return {
            "group": slugify(cleaned),
            "groupTitle": cleaned,
            "edition": "",
            "isBundle": True,
        }

    return {
        "group": slugify(base),
        "groupTitle": base,
        "edition": edition or "Standard",
        "isBundle": False,
    }


def extract_dlc_subtitle(dlc_title, parent_group_title):
    d_clean = clean_display_title(dlc_title)
    p_norm = normalize_compare(parent_group_title)
    # Пробуем аккуратно убрать имя базовой игры из начала названия дополнения
    if p_norm and normalize_compare(d_clean).startswith(p_norm):
        parts = re.split(r"[:\-]\s*", d_clean, maxsplit=1)
        if len(parts) == 2 and parts[1].strip():
            return parts[1].strip()
        pattern = re.escape(parent_group_title).replace(r"\ ", r"\s+")
        trimmed = re.sub(rf"^{pattern}\s*[:\-]?\s*", "", d_clean, flags=re.I).strip()
        if trimmed and trimmed != d_clean:
            return trimmed
    return d_clean


def fetch_raw(url, timeout=22, retries=2):
    last_code, last_err = None, ""
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read().decode("utf-8", errors="replace"), None
        except urllib.error.HTTPError as e:
            last_code, last_err = e.code, f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(0.8 * (attempt + 1))
                continue
            return last_code, "", last_err
        except Exception as e:
            last_code, last_err = None, str(e)
            if attempt < retries:
                time.sleep(0.8 * (attempt + 1))
                continue
    return last_code, "", last_err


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


def extract_ids_from_html(text):
    return dedupe_ids(STORE_LINK_RE.findall(text) + JSON_ID_RE.findall(text))


def extract_ids_from_sigl(data):
    if not isinstance(data, list):
        return []
    return dedupe_ids(
        item["id"] for item in data if isinstance(item, dict) and item.get("id")
    )


def fetch_reco_list(list_name, market, device_family, count):
    url = (
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/{list_name}"
        f"?Market={market}&Language=en-us&ItemTypes=Game&deviceFamily={device_family}"
        f"&count={count}&skipitems=0"
    )
    _, text, err = fetch_raw(url, timeout=20, retries=1)
    if err:
        return [], err
    try:
        data = json.loads(text)
    except ValueError as e:
        return [], f"JSON error: {e}"

    raw_ids = []
    for item in data.get("Items") or []:
        if isinstance(item, dict):
            pid = item.get("Id") or item.get("id") or item.get("ProductId")
            if pid:
                raw_ids.append(pid)
    return dedupe_ids(raw_ids), None


def autosuggest_products(query, market="US", lang="en-US"):
    q = urllib.parse.quote(query)
    url = (
        "https://displaycatalog.mp.microsoft.com/v7.0/productFamilies/autosuggest"
        f"?market={market}&languages={lang}&query={q}&productFamilyNames=Games"
    )
    _, text, err = fetch_raw(url, timeout=15, retries=1)
    if err:
        return []
    try:
        data = json.loads(text)
    except ValueError:
        return []
    results = []
    for block in data.get("Results") or []:
        for prod in block.get("Products") or []:
            pid = str(prod.get("ProductId") or "").strip().upper()
            title = str(prod.get("Title") or "").strip()
            if BIG_ID_RE.match(pid) and title:
                results.append((pid, title))
    return results


def resolve_pinned_titles(titles, already_ids):
    resolved = []
    seen = set(already_ids)
    for query in titles:
        q_norm = normalize_compare(query)
        found = []
        for market in ("US", "PL"):
            items = autosuggest_products(query, market=market, lang="en-US")
            if not items:
                continue
            exact, edition_matches = [], []
            for pid, title in items:
                if pid in seen or SKIP_BASE_TITLE_RE.search(title):
                    continue
                cls = classify_title(title)
                if cls["isBundle"]:
                    continue
                b_norm = normalize_compare(cls["groupTitle"])
                t_norm = normalize_compare(title)
                if b_norm == q_norm or t_norm == q_norm:
                    exact.append((edition_rank(cls["edition"]), pid, title))
                elif t_norm.startswith(q_norm + " ") and any(
                    k in t_norm for k in ("edition", "remastered", "cross gen", "xbox")
                ):
                    edition_matches.append((edition_rank(cls["edition"]), pid, title))
            picks = sorted(exact) or sorted(edition_matches)
            if picks:
                found = [picks[0]]
                break
            time.sleep(0.15)
        if found:
            _, pid, title = found[0]
            resolved.append(pid)
            seen.add(pid)
            print(f"  [PIN MATCH] {query} -> {pid} ({title})")
        else:
            print(f"  [PIN MISS] {query} (не найдено точного совпадения)")
        time.sleep(0.15)
    return resolved


def fetch_products_cached(big_ids, market, lang, cache):
    key = (market, lang)
    bucket = cache.setdefault(key, {})
    to_fetch = [bid for bid in dedupe_ids(big_ids) if bid not in bucket]
    ok_all = True
    for i in range(0, len(to_fetch), BATCH_SIZE):
        chunk = to_fetch[i:i + BATCH_SIZE]
        url = (
            "https://displaycatalog.mp.microsoft.com/v7.0/products"
            f"?bigIds={','.join(chunk)}&market={market}&languages={lang}"
        )
        _, text, err = fetch_raw(url, timeout=25, retries=2)
        time.sleep(REQUEST_DELAY)
        if err:
            print(f"  [ERROR] {market}/{lang} batch ({len(chunk)} IDs): {err}")
            ok_all = False
            continue
        try:
            data = json.loads(text)
        except ValueError as e:
            print(f"  [JSON ERROR] {market}/{lang}: {e}")
            ok_all = False
            continue
        found = set()
        for prod in data.get("Products") or []:
            pid = str(prod.get("ProductId") or "").strip().upper()
            if pid:
                bucket[pid] = prod
                found.add(pid)
        for bid in chunk:
            if bid not in found:
                bucket[bid] = None
    return {bid: bucket[bid] for bid in big_ids if bucket.get(bid)}, ok_all


def extract_best_offer(product):
    best = None
    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        for av in sku_block.get("Availabilities") or []:
            actions = av.get("Actions") or []
            price_info = (av.get("OrderManagementData") or {}).get("Price") or {}
            try:
                list_price = float(price_info.get("ListPrice") or 0)
                msrp = float(price_info.get("MSRP") or 0)
            except (TypeError, ValueError):
                continue
            if "Purchase" in actions and list_price > 0:
                if msrp < list_price:
                    msrp = list_price
                offer = {
                    "price": round(list_price, 2),
                    "msrp": round(msrp, 2),
                    "currency": str(price_info.get("CurrencyCode") or "").upper(),
                }
                if best is None or offer["price"] < best["price"]:
                    best = offer
    return best


def extract_usage_stats(product):
    if not product:
        return 0.0, 0
    priority = {"alltime": 3, "30days": 2, "7days": 1}
    best_prio, best_rating, best_count = -1, 0.0, 0
    for mp in product.get("MarketProperties") or []:
        for ud in mp.get("UsageData") or []:
            if not isinstance(ud, dict):
                continue
            span = str(ud.get("AggregateTimeSpan") or "").strip().lower()
            prio = priority.get(span, 0)
            try:
                count = int(ud.get("RatingCount") or 0)
                rating = float(ud.get("AverageRating") or 0.0)
            except (TypeError, ValueError):
                continue
            if prio > best_prio or (prio == best_prio and count > best_count):
                best_prio, best_rating, best_count = prio, rating, count
    return best_rating, best_count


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


def extract_meta(product):
    loc = (product.get("LocalizedProperties") or [{}])[0]
    props = product.get("Properties") or {}
    title = str(loc.get("ProductTitle") or "").strip()
    category = str(props.get("Category") or "").strip()
    card_img, banner_img = extract_images(product)
    return title, category, card_img, banner_img


def build_english_meta(big_ids, cache):
    us_map, _ = fetch_products_cached(big_ids, "US", "en-US", cache)
    missing = []
    for bid in big_ids:
        prod = us_map.get(bid)
        if not prod:
            missing.append(bid)
            continue
        t, _, c, b = extract_meta(prod)
        if not t or not c or not b:
            missing.append(bid)

    pl_en_map = {}
    if missing:
        pl_en_map, _ = fetch_products_cached(missing, "PL", "en-US", cache)
    pl_bucket = cache.get(("PL", "pl-PL"), {})

    meta = {}
    for bid in big_ids:
        us_prod = us_map.get(bid)
        pl_en_prod = pl_en_map.get(bid)
        pl_prod = pl_bucket.get(bid)
        primary = us_prod or pl_en_prod or pl_prod
        if not primary:
            continue
        title, category, card_img, banner_img = extract_meta(primary)
        for fb in (pl_en_prod, pl_prod):
            if fb and (not title or not category or not card_img or not banner_img):
                ft, fc, fi, fb_img = extract_meta(fb)
                title = title or ft
                category = category or fc
                card_img = card_img or fi
                banner_img = banner_img or fb_img
        meta[bid] = {
            "name": title,
            "category": category,
            "image": card_img,
            "banner": banner_img or card_img,
            "productKind": str(primary.get("ProductKind") or ""),
        }
    return meta


def extract_related_candidates(product, rel_types_seen):
    out = []
    for mp in product.get("MarketProperties") or []:
        for rel in mp.get("RelatedProducts") or []:
            if not isinstance(rel, dict):
                continue
            rid = str(rel.get("RelatedProductId") or "").strip().upper()
            rtype = str(rel.get("RelationshipType") or "").strip().lower()
            if rtype:
                rel_types_seen.add(rtype)
            if BIG_ID_RE.match(rid) and rtype in ALLOWED_REL_TYPES:
                out.append((rid, rtype))
    for sku_block in product.get("DisplaySkuAvailabilities") or []:
        sku_props = (sku_block.get("Sku") or {}).get("Properties") or {}
        for b in sku_props.get("BundledSkus") or []:
            if not isinstance(b, dict):
                continue
            bid = str(b.get("BigId") or "").strip().upper()
            if BIG_ID_RE.match(bid):
                out.append((bid, "bundled"))
    return out


def passes_popularity_gate(tier, rating, rating_count):
    if tier in (0, 1):
        # Закреплённые и хиты из TopPaid / MostPlayed
        return True
    if tier == 2:
        # BestRated: отсекаем игры с парой случайных пятёрок
        return rating_count >= MIN_RATING_COUNT_BEST and rating >= MIN_AVG_RATING_BEST
    if tier == 3:
        # New / ComingSoon / Deal
        return rating_count == 0 or (
            rating_count >= MIN_RATING_COUNT_GENERAL and rating >= MIN_AVG_RATING_GENERAL
        )
    if tier in (4, 5):
        # HTML-источники и не-закреплённые игры из старого games.json
        return rating_count >= MIN_RATING_COUNT_GENERAL and rating >= MIN_AVG_RATING_GENERAL
    # Резервный добор из SIGL (только проверенные хиты)
    return rating_count >= MIN_RATING_COUNT_FALLBACK and rating >= MIN_AVG_RATING_FALLBACK


def dlc_priority_score(title, msrp):
    bonus = 10000.0 if IMPORTANT_DLC_RE.search(title) else 0.0
    return bonus + msrp


def main():
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(
        f"=== DISCOVER GAMES ({now_utc}) | базовый лимит: {MAX_BASE_GAMES} "
        f"| макс. изданий/игру: {MAX_EDITIONS_PER_GROUP} | макс. DLC/игру: {MAX_DLC_PER_GROUP} ==="
    )

    cache = {}
    existing_data = load_json_file(GAMES_FILE, {})
    existing_games = existing_data.get("games") if isinstance(existing_data, dict) else []
    if not isinstance(existing_games, list):
        existing_games = []
    existing_ids = dedupe_ids(g.get("bigId") for g in existing_games if isinstance(g, dict))

    # 1. Метки Game Pass из SIGL
    gamepass_ids = set()
    sigl_ordered = []
    for name, url in SIGL_SOURCES:
        _, text, err = fetch_raw(url, timeout=20, retries=1)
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

    # 2. Закреплённые хиты (ID + автопоиск по названиям)
    pinned_ids = dedupe_ids(PINNED_BIG_IDS)
    pinned_from_titles = resolve_pinned_titles(PINNED_TITLES, pinned_ids)
    pinned_ids = dedupe_ids(pinned_ids + pinned_from_titles)
    pinned_set = set(pinned_ids)
    print(f"Закреплённых хитов всего: {len(pinned_ids)} (ID: {len(PINNED_BIG_IDS)}, автопоиск: {len(pinned_from_titles)})")

    # 3. Кандидаты по приоритету (tier)
    candidate_tier = {}

    def register(ids, tier):
        for cid in dedupe_ids(ids):
            if cid not in candidate_tier or tier < candidate_tier[cid]:
                candidate_tier[cid] = tier

    register(pinned_ids, 0)

    reco_total = 0
    for label, tier, list_name, market, device, count in RECO_SOURCES:
        ids, err = fetch_reco_list(list_name, market, device, count)
        if err:
            print(f"  [WARN] Reco {label}: {err}")
            continue
        print(f"  [RECO] {label}: {len(ids)} ID")
        reco_total += len(ids)
        register(ids, tier)

    for label, url in HTML_SOURCES:
        _, text, err = fetch_raw(url, timeout=20, retries=1)
        if err:
            print(f"  [WARN] {label}: {err}")
            continue
        ids = extract_ids_from_html(text)
        print(f"  [HTML] {label}: {len(ids)} ID")
        register(ids, 4)

    register(existing_ids, 5)
    # Резерв из Game Pass, только если Reco + HTML не добрали 200 популярных игр
    if reco_total < 40:
        register(sigl_ordered, 6)

    ordered_candidates = sorted(candidate_tier.keys(), key=lambda cid: candidate_tier[cid])
    print(f"Уникальных кандидатов для проверки: {len(ordered_candidates)}")

    # 4. Отбор до MAX_BASE_GAMES уникальных базовых групп
    selected_groups = {}      # group -> {"base_bid": bid, "editions": {ed_norm: bid}}
    edition_pool = {}         # group -> [(bid, cls)]
    entry_meta = {}           # bid -> metadata dict
    rel_types_seen = set()

    for i in range(0, len(ordered_candidates), BATCH_SIZE):
        if len(selected_groups) >= MAX_BASE_GAMES:
            # Добираем только закреплённые, если вдруг они шли позже (не должны)
            break
        chunk = ordered_candidates[i:i + BATCH_SIZE]
        pl_map, ok = fetch_products_cached(chunk, "PL", "pl-PL", cache)
        if not ok and not pl_map:
            continue
        us_map, _ = fetch_products_cached(chunk, "US", "en-US", cache)

        valid_ids = []
        for cid in chunk:
            pl_prod = pl_map.get(cid)
            us_prod = us_map.get(cid)
            primary = pl_prod or us_prod
            if not primary:
                continue
            if str(primary.get("ProductKind") or "") != "Game":
                continue
            # Должна быть цена (в PL или хотя бы в US для предзаказов/недоступных в PL)
            if extract_best_offer(pl_prod or {}) is None and (
                cid not in pinned_set or extract_best_offer(us_prod or {}) is None
            ):
                continue
            valid_ids.append(cid)

        if not valid_ids:
            continue

        en_meta = build_english_meta(valid_ids, cache)
        for cid in valid_ids:
            info = en_meta.get(cid)
            if not info or not info["name"]:
                continue
            if SKIP_BASE_TITLE_RE.search(info["name"]):
                continue

            tier = candidate_tier[cid]
            us_rating, us_count = extract_usage_stats(us_map.get(cid))
            pl_rating, pl_count = extract_usage_stats(pl_map.get(cid))
            rating, count = (us_rating, us_count) if us_count >= pl_count else (pl_rating, pl_count)
            # Для ComingSoon (tier 3) допускаем нулевые оценки
            if tier == 3 and count == 0 and cid in pinned_set:
                pass
            elif not passes_popularity_gate(tier, rating, count):
                continue

            cls = classify_title(info["name"])
            group = cls["group"]
            ed_norm = cls["edition"].lower()
            entry_meta[cid] = {**info, **cls, "pinned": cid in pinned_set, "ratingCount": count}

            if group in selected_groups:
                edition_pool.setdefault(group, []).append((cid, cls))
                # Если в базовом слоте лежало Premium/Deluxe, а нашёлся Standard — делаем его главным
                cur_base = selected_groups[group]["base_bid"]
                cur_ed = entry_meta[cur_base]["edition"]
                if not cls["isBundle"] and edition_rank(cls["edition"]) < edition_rank(cur_ed):
                    selected_groups[group]["base_bid"] = cid
                continue

            if len(selected_groups) >= MAX_BASE_GAMES:
                continue

            selected_groups[group] = {"base_bid": cid}
            edition_pool.setdefault(group, []).append((cid, cls))

    print(f"Отобрано базовых групп: {len(selected_groups)}/{MAX_BASE_GAMES}")

    # 5. Расширяем издания и собираем кандидаты DLC из RelatedProducts / BundledSkus
    base_bids = [g["base_bid"] for g in selected_groups.values()]
    related_map = {}  # rid -> (parent_bid, group, groupTitle, rel_type)

    # Сначала проверяем уже существующие в games.json и в selected_groups
    for g_dict in selected_groups.values():
        parent_bid = g_dict["base_bid"]
        p_info = entry_meta[parent_bid]
        for source_prod in (
            cache.get(("US", "en-US"), {}).get(parent_bid),
            cache.get(("PL", "pl-PL"), {}).get(parent_bid),
        ):
            if not source_prod:
                continue
            for rid, rtype in extract_related_candidates(source_prod, rel_types_seen):
                if rid not in entry_meta and rid not in related_map:
                    related_map[rid] = (parent_bid, p_info["group"], p_info["groupTitle"], rtype)

    # Для закреплённых игр дополнительно ищем недостающие издания через Autosuggest
    if AUTO_SEARCH_PINNED_EDITIONS:
        pinned_bases = [b for b in base_bids if entry_meta[b].get("pinned")]
        print(f"Поиск изданий через Autosuggest для {len(pinned_bases)} закреплённых игр...")
        for parent_bid in pinned_bases:
            p_info = entry_meta[parent_bid]
            q_norm = normalize_compare(p_info["groupTitle"])
            items = autosuggest_products(p_info["groupTitle"], market="US", lang="en-US")
            for pid, title in items:
                if pid in entry_meta or pid in related_map:
                    continue
                if SKIP_BASE_TITLE_RE.search(title):
                    continue
                cls = classify_title(title)
                if not cls["isBundle"] and normalize_compare(cls["groupTitle"]) == q_norm:
                    related_map[pid] = (parent_bid, p_info["group"], p_info["groupTitle"], "autosuggest")
            time.sleep(0.15)

    rel_ids = list(related_map.keys())
    print(f"Найдено связанных кандидатов (издания/DLC): {len(rel_ids)} | типы связей: {sorted(rel_types_seen)}")

    dlc_candidates = {}  # group -> list of (score, bid, info_dict)
    if rel_ids:
        pl_rel, _ = fetch_products_cached(rel_ids, "PL", "pl-PL", cache)
        us_rel, _ = fetch_products_cached(rel_ids, "US", "en-US", cache)
        en_rel = build_english_meta(rel_ids, cache)

        for rid in rel_ids:
            parent_bid, p_group, p_group_title, _ = related_map[rid]
            pl_prod = pl_rel.get(rid)
            us_prod = us_rel.get(rid)
            primary = pl_prod or us_prod
            if not primary:
                continue
            info = en_rel.get(rid)
            if not info or not info["name"]:
                continue

            kind = str(primary.get("ProductKind") or "")
            if kind == "Game":
                if SKIP_BASE_TITLE_RE.search(info["name"]):
                    continue
                offer = extract_best_offer(pl_prod or {}) or extract_best_offer(us_prod or {})
                if not offer:
                    continue
                cls = classify_title(info["name"])
                # Принимаем как издание только при совпадении группы (не тянем чужие игры)
                if cls["isBundle"] or cls["group"] != p_group:
                    continue
                entry_meta[rid] = {**info, **cls, "pinned": False}
                edition_pool.setdefault(p_group, []).append((rid, cls))
                cur_base = selected_groups[p_group]["base_bid"]
                if edition_rank(cls["edition"]) < edition_rank(entry_meta[cur_base]["edition"]):
                    selected_groups[p_group]["base_bid"] = rid

            elif kind == "Durable":
                if SKIP_DLC_TITLE_RE.search(info["name"]):
                    continue
                offer = extract_best_offer(pl_prod or {}) or extract_best_offer(us_prod or {})
                if not offer:
                    continue
                min_msrp = MIN_DLC_PRICES.get(offer["currency"], 6.0)
                if offer["msrp"] < min_msrp:
                    continue
                parent_cat = entry_meta[parent_bid].get("category") or ""
                subtitle = extract_dlc_subtitle(info["name"], p_group_title)
                dlc_info = {
                    **info,
                    "category": info["category"] or parent_cat,
                    "group": p_group,
                    "groupTitle": p_group_title,
                    "edition": subtitle if subtitle != clean_display_title(info["name"]) else "",
                    "parentBigId": parent_bid,
                    "isBundle": False,
                    "pinned": False,
                }
                score = dlc_priority_score(info["name"], offer["msrp"])
                dlc_candidates.setdefault(p_group, []).append((score, rid, dlc_info))

    # 6. Финальная сборка списка games.json
    final_games = []
    seen_final = set()
    edition_count = 0
    bundle_count = 0

    for group, g_dict in selected_groups.items():
        base_bid = g_dict["base_bid"]
        base_info = entry_meta[base_bid]
        base_type = "bundle" if base_info["isBundle"] else "game"
        if base_type == "bundle":
            bundle_count += 1
        final_games.append({
            "bigId": base_bid,
            "name": base_info["name"],
            "category": base_info["category"],
            "image": base_info["image"],
            "banner": base_info["banner"],
            "gamePass": base_bid in gamepass_ids,
            "type": base_type,
            "group": group,
            "groupTitle": base_info["groupTitle"],
            "edition": base_info["edition"],
            "parentBigId": "",
            "pinned": bool(base_info.get("pinned")),
        })
        seen_final.add(base_bid)

        # Отбираем уникальные издания в пределах MAX_EDITIONS_PER_GROUP
        extras = []
        used_editions = {base_info["edition"].lower()}
        for bid, cls in sorted(
            edition_pool.get(group, []),
            key=lambda x: (edition_rank(x[1]["edition"]), x[0]),
        ):
            if bid in seen_final or bid not in entry_meta:
                continue
            ed_key = cls["edition"].lower()
            if ed_key in used_editions:
                continue
            if len(extras) >= MAX_EDITIONS_PER_GROUP - 1:
                break
            used_editions.add(ed_key)
            extras.append(bid)
            seen_final.add(bid)

        for bid in extras:
            info = entry_meta[bid]
            final_games.append({
                "bigId": bid,
                "name": info["name"],
                "category": info["category"],
                "image": info["image"],
                "banner": info["banner"],
                "gamePass": bid in gamepass_ids,
                "type": "edition",
                "group": group,
                "groupTitle": base_info["groupTitle"],
                "edition": info["edition"],
                "parentBigId": base_bid,
                "pinned": bool(info.get("pinned")),
            })
            edition_count += 1

    # Добавляем лучшие платные DLC с общим лимитом MAX_TOTAL_DLC
    all_dlc_picked = []
    for group, items in dlc_candidates.items():
        seen_dlc_names = set()
        picked = 0
        for score, bid, d_info in sorted(items, key=lambda x: -x[0]):
            if bid in seen_final:
                continue
            d_norm = normalize_compare(d_info["name"])
            if d_norm in seen_dlc_names:
                continue
            seen_dlc_names.add(d_norm)
            all_dlc_picked.append((score, bid, d_info))
            picked += 1
            if picked >= MAX_DLC_PER_GROUP:
                break

    all_dlc_picked.sort(key=lambda x: -x[0])
    dlc_count = 0
    for _, bid, d_info in all_dlc_picked[:MAX_TOTAL_DLC]:
        if bid in seen_final:
            continue
        final_games.append({
            "bigId": bid,
            "name": d_info["name"],
            "category": d_info["category"],
            "image": d_info["image"],
            "banner": d_info["banner"],
            "gamePass": bid in gamepass_ids,
            "type": "dlc",
            "group": d_info["group"],
            "groupTitle": d_info["groupTitle"],
            "edition": d_info["edition"],
            "parentBigId": d_info["parentBigId"],
            "pinned": False,
        })
        seen_final.add(bid)
        dlc_count += 1

    output = {
        "updated_at": now_utc,
        "max_games": MAX_BASE_GAMES,
        "base_count": len(selected_groups),
        "count": len(final_games),
        "games": final_games,
    }
    with open(GAMES_FILE, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    gp_count = sum(1 for g in final_games if g["gamePass"])
    print(
        f"\nСохранено в {GAMES_FILE}: всего {len(final_games)} "
        f"(базовых групп: {len(selected_groups)}, бандлов: {bundle_count}, "
        f"доп. изданий: {edition_count}, DLC: {dlc_count}, Game Pass: {gp_count})"
    )


if __name__ == "__main__":
    main()
