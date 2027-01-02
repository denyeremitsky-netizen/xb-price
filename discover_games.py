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
PRICES_FILE = "prices.json"
LIMIT_STATE_FILE = "limit_state.json"
MAX_BASE_GAMES = 1500
MAX_EDITIONS_PER_GROUP = 4
MAX_DLC_PER_GROUP = 5
MAX_TOTAL_DLC = 800
AUTO_SEARCH_PINNED_EDITIONS = True

REQUEST_METRICS = {"total_requests": 0, "errors": 0, "rate_limited": False}

DEFAULT_LIMIT_STATE = {
    "current_limit": 1500,
    "step": 250,
    "hard_max": 4000,
    "min_days_between_bumps": 1,
    "max_duration_sec": 900,
    "max_error_rate": 0.02,
    "max_data_mb": 25,
    "last_bump_date": "",
    "last_run": {},
}

USE_RECO_SOURCES = False
USE_AUTOSUGGEST_DISCOVERY = True
AUTOSUGGEST_DELAY = 0.06
AUTOSUGGEST_MAX_RESULTS = 25

# Квоты автоподбора (неиспользованные слоты автоматически уходят в общий топ)
QUOTA_NEW = 250
QUOTA_DEAL = 400
QUOTA_TOP_PAID = 550

RECO_PAGE_SIZE = 200
RECO_MAX_PAGES = 4
RECO_LIMIT_PER_SOURCE = 600

BATCH_SIZE = 20
REQUEST_DELAY = 0.15

MIN_RATING_COUNT_NEW = 10
MIN_AVG_RATING_NEW = 3.0
MIN_RATING_COUNT_TOP_PAID = 15
MIN_AVG_RATING_TOP_PAID = 3.0
MIN_RATING_COUNT_SALES = 20
MIN_AVG_RATING_SALES = 3.0
MIN_RATING_COUNT_GENERAL = 15
MIN_AVG_RATING_GENERAL = 3.0
MIN_RATING_COUNT_SIGL = 30
MIN_AVG_RATING_SIGL = 3.0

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

ROUGH_USD_MULT = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.25,
    "PLN": 0.24,
    "TRY": 0.02,
    "UAH": 0.022,
    "KRW": 0.00075,
    "JPY": 0.0062,
}

PINNED_BIG_IDS = [
    "9NP019G7NZXT",  # Grand Theft Auto VI
    "9PN8DW2WTFF8",  # Grand Theft Auto VI Ultimate Edition
    "9NXVC0482QS5",  # It Takes Two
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
    "9N8117TM8JL3",  # Diablo IV Standard Edition
]

PINNED_TITLES = [
    "S.T.A.L.K.E.R. 2: Heart of Chornobyl",
    "Baldur's Gate 3",
    "Starfield",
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
    "Split Fiction",
]

# Расширенные запросы для широкого сбора кандидатов через рабочий эндпоинт Autosuggest
AUTOSUGGEST_QUERIES = [
    *"abcdefghijklmnopqrstuvwxyz",
    *"0123456789",
    "ab", "ac", "ad", "af", "ag", "al", "am", "an", "ap", "ar", "as", "at", "av",
    "ba", "be", "bi", "bl", "bo", "br", "bu",
    "ca", "ce", "ch", "ci", "cl", "co", "cr", "cu", "cy",
    "da", "de", "di", "do", "dr", "du", "dy",
    "ea", "ec", "ed", "el", "em", "en", "ep", "er", "es", "et", "ev", "ex",
    "fa", "fe", "fi", "fl", "fo", "fr", "fu",
    "ga", "ge", "gh", "gi", "gl", "go", "gr", "gu",
    "ha", "he", "hi", "ho", "hu", "hy",
    "ic", "id", "ig", "il", "im", "in", "ir", "is",
    "ja", "je", "jo", "ju",
    "ka", "ke", "ki", "kn", "ko",
    "la", "le", "li", "lo", "lu",
    "ma", "me", "mi", "mo", "mu", "my",
    "na", "ne", "ni", "no", "nu",
    "ob", "oc", "od", "of", "on", "op", "or", "ou", "ov",
    "pa", "pe", "ph", "pi", "pl", "po", "pr", "pu",
    "qu",
    "ra", "re", "ri", "ro", "ru",
    "sa", "sc", "se", "sh", "si", "sk", "sl", "sm", "sn", "so", "sp", "sq", "st", "su", "sw", "sy",
    "ta", "te", "th", "ti", "to", "tr", "tu", "tw",
    "ul", "un", "up", "ur",
    "va", "ve", "vi", "vo",
    "wa", "we", "wh", "wi", "wo", "wr",
    "xe", "yo", "ze", "zo",
    "aa", "ae", "ao", "au", "aw", "bb", "by", "cc", "ck", "cs",
    "dd", "ds", "ee", "ff", "gg", "hh", "ii", "io", "jj", "kk",
    "ll", "mm", "nn", "oo", "pp", "ps", "qq", "rr", "ss", "tt",
    "uu", "vv", "ww", "xx", "yy", "zz", "00", "01", "10", "20", "30",
    "2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027",
    "edition", "remastered", "definitive", "ultimate", "deluxe", "complete", "standard edition",
    "goty", "game of the year", "collection", "trilogy", "bundle", "anniversary", "enhanced",
    "director", "director's cut", "remake", "gold edition", "premium edition", "cross gen",
    "champions edition", "special edition", "legacy edition", "vault edition",
    "forza", "call of duty", "assassin", "resident evil", "star wars",
    "ea sports", "fifa", "nba", "nhl", "ufc", "f1", "wwe", "madden", "pga", "mlb",
    "sonic", "batman", "spider", "marvel", "lego", "doom", "halo", "gears",
    "elder scrolls", "fallout", "diablo", "witcher", "cyberpunk",
    "grand theft", "red dead", "far cry", "watch dogs", "ghost recon",
    "rainbow six", "division", "splinter cell", "tomb raider", "hitman",
    "mortal kombat", "street fighter", "tekken", "final fantasy", "persona",
    "yakuza", "dark souls", "elden ring", "sekiro", "monster hunter",
    "borderlands", "bioshock", "metro", "stalker", "warhammer", "total war",
    "civilization", "cities", "simulator", "need for speed", "dirt", "rally",
    "battlefield", "titanfall", "apex", "mass effect", "dragon age",
    "dead space", "silent hill", "alan wake", "control", "dishonored",
    "wolfenstein", "prey", "quake", "minecraft", "terraria", "roblox",
    "hollow knight", "cuphead", "celeste", "hades", "stardew", "subnautica",
    "rust", "ark", "dayz", "pubg", "fortnite", "destiny", "warframe",
    "ubisoft", "capcom", "sega", "bandai", "square enix", "bethesda",
    "rockstar", "devolver", "focus entertainment", "thq nordic", "deep silver", "paradox",
    "electronic arts", "ea games", "activision", "blizzard", "take two", "2k games",
    "microsoft studios", "xbox game studios", "private division", "tinybuild",
    "konami", "fromsoftware", "atlus", "remedy", "nacon", "astragon",
    "505 games", "playstack", "team17", "curve games", "raw fury",
    "outlast", "amnesia", "soma", "little nightmares", "dead by daylight",
    "sniper elite", "mafia", "max payne", "just cause", "metal gear",
    "kingdom hearts", "nier", "tales of", "dragon quest", "octopath",
    "ori", "dead cells", "slay the spire", "balatro", "vampire survivors",
    "farming", "truck", "flight", "train", "bus", "car", "moto",
    "racing", "shooter", "rpg", "jrpg", "horror", "survival", "strategy", "indie",
    "action", "adventure", "platformer", "puzzle", "roguelike", "soulslike", "souls",
    "fighting", "sports", "stealth", "tycoon", "builder", "co-op", "open world",
    "multiplayer", "simulation", "arcade", "turn based", "metroidvania",
]
AUTOSUGGEST_QUERIES = list(dict.fromkeys(AUTOSUGGEST_QUERIES))

RECO_SOURCES = [
    (
        "Reco TopPaid (PL)",
        "top_paid",
        2,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/TopPaid"
        f"?Market=PL&Language=pl-pl&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco TopPaid (US)",
        "top_paid",
        2,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/TopPaid"
        f"?Market=US&Language=en-us&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco BestSelling (PL)",
        "top_paid",
        2,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/BestSelling"
        f"?Market=PL&Language=pl-pl&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco BestSelling (US)",
        "top_paid",
        2,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/BestSelling"
        f"?Market=US&Language=en-us&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco New (PL)",
        "new",
        1,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/New"
        f"?Market=PL&Language=pl-pl&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco New (US)",
        "new",
        1,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/New"
        f"?Market=US&Language=en-us&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco Deal (PL)",
        "deal",
        2,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/Deal"
        f"?Market=PL&Language=pl-pl&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
    (
        "Reco Deal (US)",
        "deal",
        2,
        f"https://reco-public.rec.mp.microsoft.com/channels/Reco/V8.0/Lists/Computed/Deal"
        f"?Market=US&Language=en-us&ItemTypes=Game&deviceFamily=Windows.Xbox&count={RECO_PAGE_SIZE}&skipitems={{skip}}",
    ),
]

HTML_SOURCES = [
    ("xbox.com sales (PL)", "sales_html", 2, "https://www.xbox.com/pl-pl/promotions/sales/sales-and-specials"),
    ("xbox.com sales (US)", "sales_html", 2, "https://www.xbox.com/en-us/promotions/sales/sales-and-specials"),
    ("xbox.com all-games (PL)", "all_games", 3, "https://www.xbox.com/pl-pl/games/all-games/console"),
    ("xbox.com all-games (US)", "all_games", 3, "https://www.xbox.com/en-us/games/all-games/console"),
    ("xbox.com new-releases (PL)", "new", 1, "https://www.xbox.com/pl-PL/games/browse/DynamicImprovement-NewReleases"),
    ("xbox.com new-releases (US)", "new", 1, "https://www.xbox.com/en-US/games/browse/DynamicImprovement-NewReleases"),
    ("xbox.com coming-soon (PL)", "new", 1, "https://www.xbox.com/pl-PL/games/browse/DynamicImprovement-ComingSoon"),
    ("xbox.com coming-soon (US)", "new", 1, "https://www.xbox.com/en-US/games/browse/DynamicImprovement-ComingSoon"),
    ("xbox.com top-paid (PL)", "top_paid", 2, "https://www.xbox.com/pl-PL/games/browse/DynamicImprovement-TopPaid"),
    ("xbox.com top-paid (US)", "top_paid", 2, "https://www.xbox.com/en-US/games/browse/DynamicImprovement-TopPaid"),
    ("xbox.com best-selling (PL)", "top_paid", 2, "https://www.xbox.com/pl-PL/games/browse/DynamicImprovement-BestSelling"),
    ("xbox.com best-selling (US)", "top_paid", 2, "https://www.xbox.com/en-US/games/browse/DynamicImprovement-BestSelling"),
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
    r"\b(expansion|story|dlc|season pass|expansion pass|add-ons?\s+bundle|"
    r"phantom liberty|shadow of the erdtree|chapter|episode|campaign|car pass|"
    r"year \d+ pass|upgrade|blood and wine|hearts of stone|shattered space|"
    r"vessel of hatred)\b",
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
    "extends",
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
    return re.sub(r"\s+", " ", s).strip()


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
    p_clean = clean_display_title(parent_group_title)
    if p_clean:
        pattern = re.escape(p_clean).replace(r"\ ", r"\s+")
        trimmed = re.sub(rf"^{pattern}\s*[:\-]\s*", "", d_clean, flags=re.I).strip()
        if trimmed and trimmed != d_clean:
            return trimmed
        trimmed = re.sub(rf"^{pattern}\s+", "", d_clean, flags=re.I).strip()
        if trimmed and trimmed != d_clean and len(trimmed) < len(d_clean):
            return trimmed
    return d_clean


def fetch_raw(url, timeout=22, retries=2):
    last_code, last_err = None, ""
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=HEADERS)
        REQUEST_METRICS["total_requests"] += 1
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read().decode("utf-8", errors="replace"), None
        except urllib.error.HTTPError as e:
            last_code, last_err = e.code, f"HTTP {e.code}"
            REQUEST_METRICS["errors"] += 1
            if e.code == 429:
                REQUEST_METRICS["rate_limited"] = True
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(0.8 * (attempt + 1))
                continue
            return last_code, "", last_err
        except Exception as e:
            last_code, last_err = None, str(e)
            REQUEST_METRICS["errors"] += 1
            if attempt < retries:
                time.sleep(0.8 * (attempt + 1))
                continue
            return last_code, "", last_err


def load_limit_state(today):
    state = dict(DEFAULT_LIMIT_STATE)
    state["last_bump_date"] = today
    if os.path.exists(LIMIT_STATE_FILE):
        try:
            with open(LIMIT_STATE_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                state.update(saved)
        except (OSError, ValueError) as exc:
            print(f"[WARN] Не удалось прочитать {LIMIT_STATE_FILE}: {exc}. Используются значения по умолчанию.")

    for key in ("current_limit", "step", "hard_max", "min_days_between_bumps"):
        try:
            state[key] = int(state[key])
        except (TypeError, ValueError):
            state[key] = DEFAULT_LIMIT_STATE[key]
    for key in ("max_duration_sec", "max_error_rate", "max_data_mb"):
        try:
            state[key] = float(state[key])
        except (TypeError, ValueError):
            state[key] = DEFAULT_LIMIT_STATE[key]
    if not isinstance(state.get("last_run"), dict):
        state["last_run"] = {}
    return state


def save_limit_state(state):
    with open(LIMIT_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")


def finish_limit_run(state, started_at, success):
    today = datetime.now(timezone.utc).date()
    duration_elapsed = time.monotonic() - started_at
    duration_sec = round(duration_elapsed, 3)
    data_bytes = sum(
        os.path.getsize(path)
        for path in (GAMES_FILE, PRICES_FILE)
        if os.path.exists(path)
    )
    data_mb = data_bytes / (1024 * 1024)
    current_limit = state["current_limit"]
    stop_reasons = []

    if not success:
        stop_reasons.append("Прогон завершился с ошибкой")
    else:
        if current_limit >= state["hard_max"]:
            stop_reasons.append("Достигнут hard_max")
        try:
            last_bump = datetime.strptime(state["last_bump_date"], "%Y-%m-%d").date()
            days_since_bump = (today - last_bump).days
            if days_since_bump < state["min_days_between_bumps"]:
                stop_reasons.append(
                    f"С последнего повышения прошло {days_since_bump} дн.; "
                    f"требуется не меньше {state['min_days_between_bumps']} дн."
                )
        except (TypeError, ValueError):
            stop_reasons.append("Некорректная дата last_bump_date")
        if duration_elapsed > state["max_duration_sec"]:
            stop_reasons.append(
                f"Длительность {duration_sec:.3f} с превышает лимит "
                f"{state['max_duration_sec']:.3f} с"
            )
        error_rate = REQUEST_METRICS["errors"] / max(REQUEST_METRICS["total_requests"], 1)
        if REQUEST_METRICS["rate_limited"]:
            stop_reasons.append("Получен HTTP 429 / сработал rate-limit")
        if error_rate > state["max_error_rate"]:
            stop_reasons.append(
                f"Доля ошибок {error_rate:.2%} превышает лимит {state['max_error_rate']:.2%}"
            )
        if data_mb > state["max_data_mb"]:
            stop_reasons.append(
                f"Размер games.json + prices.json {data_mb:.3f} МБ превышает "
                f"лимит {state['max_data_mb']:.3f} МБ"
            )

    bumped = success and not stop_reasons
    if bumped:
        state["current_limit"] = min(
            current_limit + state["step"],
            state["hard_max"],
        )
        state["last_bump_date"] = today.strftime("%Y-%m-%d")
    stop_reason = "; ".join(stop_reasons) if stop_reasons else "Все предохранители пройдены"
    state["last_run"] = {
        "date": today.strftime("%Y-%m-%d"),
        "duration_sec": duration_sec,
        "errors": REQUEST_METRICS["errors"],
        "total_requests": REQUEST_METRICS["total_requests"],
        "rate_limited": REQUEST_METRICS["rate_limited"],
        "data_mb": round(data_mb, 3),
        "bumped": bumped,
        "stop_reason": stop_reason,
    }
    save_limit_state(state)
    outcome = "повышен до " + str(state["current_limit"]) if bumped else "без изменений"
    print(
        f"[LIMIT] {outcome} | {duration_sec:.1f} с | "
        f"ошибки {REQUEST_METRICS['errors']}/{REQUEST_METRICS['total_requests']} | "
        f"429={REQUEST_METRICS['rate_limited']} | данные {data_mb:.2f} МБ | {stop_reason}"
    )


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


def extract_ids_from_reco(data):
    if not isinstance(data, dict):
        return []
    items = data.get("Items") or data.get("items") or []
    found = []
    for item in items:
        if not isinstance(item, dict):
            continue
        pid = item.get("Id") or item.get("id") or item.get("ProductId") or item.get("productId")
        if pid:
            found.append(pid)
    return dedupe_ids(found)


def fetch_reco_source(label, url_template):
    collected = []
    seen = set()
    skip = 0
    for _ in range(RECO_MAX_PAGES):
        url = url_template.format(skip=skip)
        _, text, err = fetch_raw(url, timeout=8, retries=0)
        if err:
            print(f"  [WARN] {label}: {err}; используется HTML fallback")
            break
        try:
            data = json.loads(text)
        except ValueError:
            print(f"  [WARN] {label}: невалидный JSON; используется HTML fallback")
            break
        page_ids = extract_ids_from_reco(data)
        if not page_ids:
            if skip == 0:
                print(f"  [WARN] {label}: API вернул пустой список; используется HTML fallback")
            break
        added = 0
        for pid in page_ids:
            if pid not in seen:
                seen.add(pid)
                collected.append(pid)
                added += 1
        if added == 0 or len(collected) >= RECO_LIMIT_PER_SOURCE or len(page_ids) < 50:
            break
        skip += len(page_ids)
        time.sleep(0.15)
    return collected[:RECO_LIMIT_PER_SOURCE]


def autosuggest_products(query, market="US", lang="en-US", max_results=None):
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
                if max_results and len(results) >= max_results:
                    return results
    return results


def collect_autosuggest_candidates(market="US", lang="en-US"):
    ids = []
    seen = set()
    for q in AUTOSUGGEST_QUERIES:
        items = autosuggest_products(q, market=market, lang=lang, max_results=AUTOSUGGEST_MAX_RESULTS)
        for pid, _ in items:
            if pid not in seen:
                seen.add(pid)
                ids.append(pid)
        time.sleep(AUTOSUGGEST_DELAY)
    return ids


def resolve_pinned_titles(titles, already_ids):
    resolved = []
    seen = set(already_ids)
    for query in titles:
        q_norm = normalize_compare(query)
        found = []
        raw_preview = []
        for market in ("US", "PL"):
            items = autosuggest_products(query, market=market, lang="en-US")
            if not items:
                continue
            if not raw_preview:
                raw_preview = items[:3]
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
        elif raw_preview:
            preview = ", ".join(f"{pid} ({title})" for pid, title in raw_preview)
            print(f"  [PIN MISS] {query} -> нет точного совпадения (варианты: {preview})")
        else:
            print(f"  [PIN MISS] {query} -> пустой ответ Autosuggest")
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
            if "Purchase" not in actions and "PreOrder" not in actions:
                continue
            price_info = (av.get("OrderManagementData") or {}).get("Price") or {}
            try:
                list_price = float(price_info.get("ListPrice") or 0)
                msrp = float(price_info.get("MSRP") or 0)
            except (TypeError, ValueError):
                continue
            if list_price > 0:
                if msrp < list_price:
                    msrp = list_price
                discount_pct = int(round((1.0 - list_price / msrp) * 100)) if msrp > list_price else 0
                offer = {
                    "price": round(list_price, 2),
                    "msrp": round(msrp, 2),
                    "currency": str(price_info.get("CurrencyCode") or "").upper(),
                    "discount": max(0, discount_pct),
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


def passes_popularity_gate(sources, rating, rating_count):
    if "pinned" in sources:
        return True
    if "new" in sources:
        return rating_count == 0 or (
            rating_count >= MIN_RATING_COUNT_NEW and rating >= MIN_AVG_RATING_NEW
        )
    if "top_paid" in sources:
        return rating_count == 0 or (
            rating_count >= MIN_RATING_COUNT_TOP_PAID and rating >= MIN_AVG_RATING_TOP_PAID
        )
    if "deal" in sources or "sales_html" in sources:
        return rating_count == 0 or (
            rating_count >= MIN_RATING_COUNT_SALES and rating >= MIN_AVG_RATING_SALES
        )
    if "autosuggest" in sources or "all_games" in sources or "existing" in sources:
        return rating_count == 0 or (
            rating_count >= MIN_RATING_COUNT_GENERAL and rating >= MIN_AVG_RATING_GENERAL
        )
    return rating_count >= MIN_RATING_COUNT_SIGL and rating >= MIN_AVG_RATING_SIGL


def dlc_priority_score(title, msrp, currency):
    usd_est = msrp * ROUGH_USD_MULT.get(currency, 1.0)
    bonus = 10000.0 if IMPORTANT_DLC_RE.search(title) else 0.0
    return bonus + usd_est


def run_discovery(state):
    global MAX_BASE_GAMES
    now_dt = datetime.now(timezone.utc)
    now_utc = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    MAX_BASE_GAMES = state["current_limit"]
    REQUEST_METRICS.update(total_requests=0, errors=0, rate_limited=False)
    print(
        f"=== DISCOVER GAMES ({now_utc}) | базовый лимит: {MAX_BASE_GAMES} "
        f"| макс. изданий/игру: {MAX_EDITIONS_PER_GROUP} | макс. DLC/игру: {MAX_DLC_PER_GROUP} "
        f"| макс. всего DLC: {MAX_TOTAL_DLC} ==="
    )

    cache = {}
    existing_data = load_json_file(GAMES_FILE, {})
    existing_games = existing_data.get("games") if isinstance(existing_data, dict) else []
    if not isinstance(existing_games, list):
        existing_games = []
    existing_ids = dedupe_ids(g.get("bigId") for g in existing_games if isinstance(g, dict))

    gamepass_ids = set()
    sigl_ordered = []
    sigl_ids_by_source = {}
    for name, url in SIGL_SOURCES:
        sigl_ids_by_source[name] = []
        _, text, err = fetch_raw(url, timeout=20, retries=1)
        if err:
            print(f"  [WARN] {name}: {err}")
            continue
        try:
            ids = extract_ids_from_sigl(json.loads(text))
        except ValueError:
            ids = []
        print(f"  [SIGL] {name}: {len(ids)} ID")
        sigl_ids_by_source[name] = ids
        gamepass_ids.update(ids)
        sigl_ordered.extend(ids)

    pinned_ids = dedupe_ids(PINNED_BIG_IDS)
    pinned_from_titles = resolve_pinned_titles(PINNED_TITLES, pinned_ids)
    pinned_ids = dedupe_ids(pinned_ids + pinned_from_titles)
    pinned_set = set(pinned_ids)
    pinned_order = {pid: idx for idx, pid in enumerate(pinned_ids)}
    print(
        f"Закреплённых хитов всего: {len(pinned_ids)} "
        f"(ID: {len(PINNED_BIG_IDS)}, автопоиск: {len(pinned_from_titles)})"
    )

    candidate_tier = {}
    candidate_sources = {}
    candidate_ranks = {}
    source_id_sets = {}

    def register(ids, source_tag, tier, source_label=None):
        unique_ids = dedupe_ids(ids)
        if source_label:
            source_id_sets.setdefault(source_label, set()).update(unique_ids)
        for idx, cid in enumerate(unique_ids):
            if cid not in candidate_tier or tier < candidate_tier[cid]:
                candidate_tier[cid] = tier
            candidate_sources.setdefault(cid, set()).add(source_tag)
            ranks = candidate_ranks.setdefault(cid, {})
            if source_tag not in ranks or idx < ranks[source_tag]:
                ranks[source_tag] = idx

    register(PINNED_BIG_IDS, "pinned", 0, "Pinned IDs")
    register(pinned_from_titles, "pinned", 0, "Pinned title Autosuggest")

    if USE_RECO_SOURCES:
        for label, source_tag, tier, url_template in RECO_SOURCES:
            ids = fetch_reco_source(label, url_template)
            print(f"  [RECO] {label}: {len(ids)} ID")
            register(ids, source_tag, tier, label)
    else:
        print("  [RECO] Пропущено (USE_RECO_SOURCES = False)")

    for label, source_tag, tier, url in HTML_SOURCES:
        source_id_sets.setdefault(label, set())
        _, text, err = fetch_raw(url, timeout=20, retries=1)
        if err:
            print(f"  [WARN] {label}: {err}")
            continue
        ids = extract_ids_from_html(text)
        print(f"  [HTML] {label}: {len(ids)} ID")
        register(ids, source_tag, tier, label)

    if USE_AUTOSUGGEST_DISCOVERY:
        for market, lang in (("US", "en-US"), ("PL", "pl-PL")):
            source_id_sets.setdefault(f"Autosuggest {market}/{lang} (expanded)", set())
            ids = collect_autosuggest_candidates(market=market, lang=lang)
            print(f"  [AUTOSUGGEST] {market}/{lang}: {len(ids)} ID")
            register(ids, "autosuggest", 3, f"Autosuggest {market}/{lang} (expanded)")

    register(existing_ids, "existing", 4, "Existing catalog")
    for label, ids in sigl_ids_by_source.items():
        source_id_sets[label] = set(dedupe_ids(ids))
    register(sigl_ordered, "sigl", 5, "Game Pass SIGL (PL + US)")

    ordered_candidates = sorted(candidate_tier.keys(), key=lambda cid: candidate_tier[cid])
    print(f"Уникальных кандидатов для полной оценки: {len(ordered_candidates)}")

    all_groups = {}
    edition_pool = {}
    entry_meta = {}
    pinned_drop_reasons = {}
    rel_types_seen = set()

    for i in range(0, len(ordered_candidates), BATCH_SIZE):
        chunk = ordered_candidates[i:i + BATCH_SIZE]
        pl_map, ok = fetch_products_cached(chunk, "PL", "pl-PL", cache)
        if not ok and not pl_map:
            for cid in chunk:
                if cid in pinned_set:
                    pinned_drop_reasons[cid] = "ошибка запроса PL"
            continue
        us_map, _ = fetch_products_cached(chunk, "US", "en-US", cache)

        valid_ids = []
        best_offers = {}
        for cid in chunk:
            pl_prod = pl_map.get(cid)
            us_prod = us_map.get(cid)
            primary = pl_prod or us_prod
            is_pinned = cid in pinned_set
            if not primary:
                if is_pinned:
                    pinned_drop_reasons[cid] = "не найден в PL/US"
                continue
            kind = str(primary.get("ProductKind") or "")
            if kind != "Game":
                if is_pinned:
                    pinned_drop_reasons[cid] = f"ProductKind={kind}"
                continue
            pl_offer = extract_best_offer(pl_prod or {})
            us_offer = extract_best_offer(us_prod or {}) if (is_pinned and pl_offer is None) else None
            if pl_offer is None and us_offer is None:
                if is_pinned:
                    pinned_drop_reasons[cid] = "нет активного оффера с ценой (PL/US)"
                continue
            best_offers[cid] = pl_offer or us_offer
            valid_ids.append(cid)

        if not valid_ids:
            continue

        en_meta = build_english_meta(valid_ids, cache)
        for cid in valid_ids:
            is_pinned = cid in pinned_set
            info = en_meta.get(cid)
            if not info or not info["name"]:
                if is_pinned:
                    pinned_drop_reasons[cid] = "пустое название"
                continue
            if SKIP_BASE_TITLE_RE.search(info["name"]):
                if is_pinned:
                    pinned_drop_reasons[cid] = f"отфильтровано по названию ({info['name']})"
                continue

            sources = candidate_sources.get(cid, set())
            ranks = candidate_ranks.get(cid, {})
            tier = candidate_tier[cid]
            us_rating, us_count = extract_usage_stats(us_map.get(cid))
            pl_rating, pl_count = extract_usage_stats(pl_map.get(cid))
            rating, count = (us_rating, us_count) if us_count >= pl_count else (pl_rating, pl_count)
            discount = best_offers[cid]["discount"]

            if not is_pinned and not passes_popularity_gate(sources, rating, count):
                continue

            cls = classify_title(info["name"])
            group = cls["group"]
            entry_meta[cid] = {
                **info,
                **cls,
                "pinned": is_pinned,
                "rating": rating,
                "ratingCount": count,
                "discount": discount,
            }
            edition_pool.setdefault(group, []).append((cid, cls))

            order_idx = pinned_order.get(cid, 100000)
            base_key = (bool(cls["isBundle"]), edition_rank(cls["edition"]), 0 if is_pinned else 1, cid)

            if group not in all_groups:
                all_groups[group] = {
                    "base_bid": cid,
                    "base_order": order_idx,
                    "base_key": base_key,
                    "pinned": is_pinned,
                    "best_tier": tier,
                    "rating": rating,
                    "rating_count": count,
                    "sources": set(sources),
                    "source_ranks": dict(ranks),
                    "best_discount": discount,
                }
            else:
                g = all_groups[group]
                if is_pinned:
                    g["pinned"] = True
                if order_idx < g["base_order"]:
                    g["base_order"] = order_idx
                if tier < g["best_tier"]:
                    g["best_tier"] = tier
                if count > g["rating_count"] or (count == g["rating_count"] and rating > g["rating"]):
                    g["rating_count"] = count
                    g["rating"] = rating
                g["sources"].update(sources)
                for sk, sv in ranks.items():
                    if sk not in g["source_ranks"] or sv < g["source_ranks"][sk]:
                        g["source_ranks"][sk] = sv
                if discount > g["best_discount"]:
                    g["best_discount"] = discount
                if base_key < g["base_key"]:
                    g["base_bid"] = cid
                    g["base_key"] = base_key

    for pid in pinned_ids:
        if pid not in entry_meta:
            print(f"  [PIN DROPPED] {pid} -> {pinned_drop_reasons.get(pid, 'не прошёл отбор')}")

    selected_groups = {}

    def add_group(group_key):
        if group_key not in selected_groups and len(selected_groups) < MAX_BASE_GAMES:
            selected_groups[group_key] = all_groups[group_key]
            return True
        return False

    pinned_candidates = sorted(
        (k for k, g in all_groups.items() if g["pinned"]),
        key=lambda k: (all_groups[k]["base_order"], k),
    )
    for k in pinned_candidates:
        add_group(k)
    cnt_pinned = len(selected_groups)

    new_candidates = sorted(
        (k for k, g in all_groups.items() if k not in selected_groups and "new" in g["sources"]),
        key=lambda k: (all_groups[k]["source_ranks"].get("new", 99999), -all_groups[k]["rating_count"], k),
    )
    cnt_new = 0
    for k in new_candidates:
        if cnt_new >= QUOTA_NEW or len(selected_groups) >= MAX_BASE_GAMES:
            break
        if add_group(k):
            cnt_new += 1

    deal_candidates = sorted(
        (
            k for k, g in all_groups.items()
            if k not in selected_groups and (g["best_discount"] > 0 or "deal" in g["sources"] or "sales_html" in g["sources"])
        ),
        key=lambda k: (
            -(all_groups[k]["best_discount"] * 15.0 + min(all_groups[k]["rating_count"], 5000) * 0.1),
            all_groups[k]["source_ranks"].get("deal", 99999),
            k,
        ),
    )
    cnt_deal = 0
    for k in deal_candidates:
        if cnt_deal >= QUOTA_DEAL or len(selected_groups) >= MAX_BASE_GAMES:
            break
        if add_group(k):
            cnt_deal += 1

    top_paid_candidates = sorted(
        (k for k, g in all_groups.items() if k not in selected_groups and "top_paid" in g["sources"]),
        key=lambda k: (all_groups[k]["source_ranks"].get("top_paid", 99999), -all_groups[k]["rating_count"], k),
    )
    cnt_top = 0
    for k in top_paid_candidates:
        if cnt_top >= QUOTA_TOP_PAID or len(selected_groups) >= MAX_BASE_GAMES:
            break
        if add_group(k):
            cnt_top += 1

    def global_fill_key(k):
        g = all_groups[k]
        source_bonus = 1000.0 if g["best_tier"] <= 2 else (300.0 if g["best_tier"] <= 3 else 0.0)
        quality_factor = max(0.5, min(1.0, g["rating"] / 5.0)) if g["rating"] > 0 else 0.65
        score = g["rating_count"] * quality_factor + source_bonus + g["best_discount"] * 10.0
        return (-score, k)

    cnt_fill = 0
    for k in sorted((k for k in all_groups if k not in selected_groups), key=global_fill_key):
        if len(selected_groups) >= MAX_BASE_GAMES:
            break
        if add_group(k):
            cnt_fill += 1

    print(
        f"Отобрано базовых групп: {len(selected_groups)}/{MAX_BASE_GAMES} "
        f"(всего подходящих: {len(all_groups)} | закреплено: {cnt_pinned}, "
        f"новинки: {cnt_new}, скидки: {cnt_deal}, "
        f"топ платных: {cnt_top}, добор: {cnt_fill})"
    )

    related_map = {}

    for group, g_dict in selected_groups.items():
        parent_bid = g_dict["base_bid"]
        p_info = entry_meta[parent_bid]
        source_bids = dedupe_ids([parent_bid] + [bid for bid, _ in edition_pool.get(group, [])])
        for sbid in source_bids:
            for source_prod in (
                cache.get(("US", "en-US"), {}).get(sbid),
                cache.get(("PL", "pl-PL"), {}).get(sbid),
            ):
                if not source_prod:
                    continue
                for rid, rtype in extract_related_candidates(source_prod, rel_types_seen):
                    if rid not in entry_meta and rid not in related_map:
                        related_map[rid] = (parent_bid, group, p_info["groupTitle"], rtype)

    if AUTO_SEARCH_PINNED_EDITIONS:
        pinned_bases = [g["base_bid"] for g in selected_groups.values() if g["pinned"]]
        print(f"Поиск изданий через Autosuggest для {len(pinned_bases)} закреплённых групп...")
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

    dlc_candidates = {}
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
                if cls["isBundle"] or cls["group"] != p_group:
                    continue
                entry_meta[rid] = {
                    **info,
                    **cls,
                    "pinned": False,
                }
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
                    "isBundle": False,
                    "pinned": False,
                }
                score = dlc_priority_score(info["name"], offer["msrp"], offer["currency"])
                dlc_candidates.setdefault(p_group, []).append((score, rid, dlc_info))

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
            "pinned": bool(g_dict["pinned"]),
        })
        seen_final.add(base_bid)

        extras = []
        used_editions = {base_info["edition"].lower()}
        for bid, cls in sorted(
            edition_pool.get(group, []),
            key=lambda x: (0 if entry_meta.get(x[0], {}).get("pinned") else 1, edition_rank(x[1]["edition"]), x[0]),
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
        final_parent = selected_groups[d_info["group"]]["base_bid"]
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
            "parentBigId": final_parent,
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
        f"(базовых групп: {len(selected_groups)}, закреплённых: {cnt_pinned}, "
        f"бандлов: {bundle_count}, доп. изданий: {edition_count}, DLC: {dlc_count}, "
        f"Game Pass: {gp_count})"
    )
    print(
        f"[SUMMARY] Базовые группы {len(selected_groups)}/{MAX_BASE_GAMES}: "
        f"новинки={cnt_new}, скидки={cnt_deal}, топ платных={cnt_top}, добор={cnt_fill}"
    )
    print("[SOURCE IDS] Уникальные ID по каждому источнику:")
    for label, ids in source_id_sets.items():
        print(f"  {label}: {len(ids)}")


def main():
    started_at = time.monotonic()
    success = False
    state = load_limit_state(datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    global MAX_BASE_GAMES
    MAX_BASE_GAMES = state["current_limit"]
    REQUEST_METRICS.update(total_requests=0, errors=0, rate_limited=False)
    try:
        run_discovery(state)
        success = True
    finally:
        finish_limit_run(state, started_at, success)


if __name__ == "__main__":
    main()
