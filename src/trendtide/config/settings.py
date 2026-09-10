import os
from collections.abc import Iterable

from dotenv import load_dotenv

load_dotenv()


def parse_bool(value: str) -> bool:
    return value.lower() in {"1", "true", "yes", "on"}


def parse_csv_env(name: str, default: Iterable[str]) -> list[str]:
    raw_value = os.getenv(name)
    if not raw_value:
        return list(default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


TREND_REGION_PRESETS = {
    "core": ["CA", "AU", "NZ", "GB", "US"],
    "ca": ["CA"],
    "au": ["AU"],
    "nz": ["NZ"],
    "us": ["US"],
    "gb": ["GB"],
}

TREND_REGION_DEFAULT = os.getenv("CHAOXUN_TREND_REGION", "core").lower().strip()


SEED_SCAN_LIMIT = int(os.getenv("CHAOXUN_SEED_LIMIT", "8"))
AUTOCOMPLETE_LIMIT_PER_SEED = int(os.getenv("CHAOXUN_AUTOCOMPLETE_LIMIT", "10"))
AUTOCOMPLETE_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS", "4"))
AUTOCOMPLETE_RETRIES = int(os.getenv("CHAOXUN_AUTOCOMPLETE_RETRIES", "2"))
TREND_GEOS = parse_csv_env(
    "CHAOXUN_TREND_GEOS",
    TREND_REGION_PRESETS.get(TREND_REGION_DEFAULT, TREND_REGION_PRESETS["core"]),
)
TREND_TIMEFRAME = os.getenv("CHAOXUN_TREND_TIMEFRAME", "now 7-d")
TREND_SLEEP_SECONDS = float(os.getenv("CHAOXUN_TREND_SLEEP_SECONDS", "1.5"))
TREND_429_COOLDOWN_SECONDS = float(os.getenv("CHAOXUN_TREND_429_COOLDOWN_SECONDS", "60"))
TREND_REQUEST_RETRIES = int(os.getenv("CHAOXUN_TREND_REQUEST_RETRIES", "2"))
TREND_REQUEST_BACKOFF_FACTOR = float(os.getenv("CHAOXUN_TREND_REQUEST_BACKOFF_FACTOR", "0.5"))
MIN_RISING_VALUE = int(os.getenv("CHAOXUN_MIN_RISING_VALUE", "1"))
TRENDS_ENABLED = parse_bool(os.getenv("CHAOXUN_TRENDS_ENABLED", "true"))

CACHE_PATH = os.getenv("CHAOXUN_CACHE_PATH", "data/trendtide_v4_cache.json")
REPORT_TOP_N = int(os.getenv("CHAOXUN_REPORT_TOP_N", "5"))
BLACKLIST_KEYWORDS = parse_csv_env(
    "CHAOXUN_BLACKLIST_KEYWORDS",
    [
        "lyrics",
        "song",
        "music video",
        "movie",
        "film",
        "cinema",
        "tv series",
        "episode",
        "ep ",
        "season ",
        "recap",
        "spoiler",
        "ending explained",
        "cast",
        "trailer",
        "roblx",
        "roblox",
        "wordle",
        "answer key",
        "answers",
        "cheat code",
        "redeem code",
        "gift code",
        "promo code",
        "coupon",
        "torrent",
        "crack",
        "pirated",
        "porn",
        "nsfw",
        "weather",
        "lottery",
        "election",
        "president",
        "war",
        "breaking news",
    ],
)
HOTSPOT_KEYWORDS = parse_csv_env(
    "CHAOXUN_HOTSPOT_KEYWORDS",
    [
        "breaking news",
        "viral",
        "celebrity",
        "actor",
        "actress",
        "movie",
        "series",
        "tv",
        "netflix",
        "game score",
        "world cup",
        "election",
        "lawsuit",
        "court",
        "exam",
        "results",
        "trending",
        "controversy",
        "leak",
    ],
)
