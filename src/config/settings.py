import os
from collections.abc import Iterable

from dotenv import load_dotenv

load_dotenv()


def parse_csv_env(name: str, default: Iterable[str]) -> list[str]:
    raw_value = os.getenv(name)
    if not raw_value:
        return list(default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


def get_env(name: str, legacy_name: str, default: str) -> str:
    return os.getenv(name) or os.getenv(legacy_name) or default


def parse_bool(value: str) -> bool:
    return value.lower() in {"1", "true", "yes", "on"}


def parse_csv_env_with_legacy(name: str, legacy_name: str, default: Iterable[str]) -> list[str]:
    raw_value = os.getenv(name) or os.getenv(legacy_name)
    if not raw_value:
        return list(default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


DEFAULT_TREND_GEOS = [
    "GB",
    "DE",
    "FR",
    "NL",
    "SE",
    "NO",
    "DK",
    "FI",
    "PL",
    "IE",
    "AT",
    "CH",
    "IT",
    "ES",
    "PT",
    "RU",
    "US",
    "CA",
    "AU",
]

TREND_REGION_PRESETS = {
    "core": ["GB", "US"],
    "europe": ["GB", "DE", "FR", "NL", "SE", "NO", "DK", "FI", "PL", "IE", "AT", "CH", "IT", "ES", "PT", "RU"],
    "north_america": ["US", "CA"],
    "americas": ["US", "CA", "MX", "BR", "AR", "CL", "CO", "PE"],
    "global": [
        "GB",
        "DE",
        "FR",
        "NL",
        "SE",
        "NO",
        "DK",
        "FI",
        "PL",
        "IE",
        "AT",
        "CH",
        "IT",
        "ES",
        "PT",
        "RU",
        "US",
        "CA",
        "AU",
    ],
}

TREND_REGION_DEFAULT = os.getenv("CHAOXUN_TREND_REGION", "core").lower().strip()


AI_API_KEY = os.getenv("AI_API_KEY")
AI_BASE_URL = os.getenv("AI_BASE_URL", "https://api.deepseek.com")
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")
AI_ENABLED = parse_bool(os.getenv("CHAOXUN_AI_ENABLED", "true"))
AI_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AI_TIMEOUT_SECONDS", "20"))
AI_MAX_RETRIES = int(os.getenv("CHAOXUN_AI_MAX_RETRIES", "1"))
AI_BATCH_SIZE = int(os.getenv("CHAOXUN_AI_BATCH_SIZE", "8"))
AI_ANALYSIS_TOP_N = int(os.getenv("CHAOXUN_AI_ANALYSIS_TOP_N", "60"))
AI_PROGRESS_ENABLED = parse_bool(os.getenv("CHAOXUN_AI_PROGRESS_ENABLED", "true"))

SEED_SCAN_LIMIT = int(os.getenv("CHAOXUN_SEED_LIMIT", "8"))
AUTOCOMPLETE_LIMIT_PER_SEED = int(os.getenv("CHAOXUN_AUTOCOMPLETE_LIMIT", "10"))
AUTOCOMPLETE_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS", "4"))
AUTOCOMPLETE_RETRIES = int(os.getenv("CHAOXUN_AUTOCOMPLETE_RETRIES", "2"))
TREND_GEO = os.getenv("CHAOXUN_TREND_GEO", "GB")
if TREND_REGION_DEFAULT == "core":
    TREND_GEOS = TREND_REGION_PRESETS["core"]
else:
    TREND_GEOS = parse_csv_env(
        "CHAOXUN_TREND_GEOS",
        TREND_REGION_PRESETS.get(TREND_REGION_DEFAULT, DEFAULT_TREND_GEOS),
    )
TREND_TIMEFRAME = os.getenv("CHAOXUN_TREND_TIMEFRAME", "now 7-d")
TREND_SLEEP_SECONDS = float(os.getenv("CHAOXUN_TREND_SLEEP_SECONDS", "1.5"))
TREND_429_COOLDOWN_SECONDS = float(os.getenv("CHAOXUN_TREND_429_COOLDOWN_SECONDS", "60"))
TREND_REQUEST_RETRIES = int(os.getenv("CHAOXUN_TREND_REQUEST_RETRIES", "2"))
TREND_REQUEST_BACKOFF_FACTOR = float(os.getenv("CHAOXUN_TREND_REQUEST_BACKOFF_FACTOR", "0.5"))
MIN_RISING_VALUE = int(os.getenv("CHAOXUN_MIN_RISING_VALUE", "1"))
TRENDS_ENABLED = parse_bool(os.getenv("CHAOXUN_TRENDS_ENABLED", "true"))

HISTORY_DB_PATH = os.getenv("CHAOXUN_HISTORY_DB_PATH", "data/trendtide.sqlite3")
ENABLE_HISTORY = parse_bool(os.getenv("CHAOXUN_HISTORY_ENABLED", "true"))
ENABLE_DASHBOARD = parse_bool(os.getenv("CHAOXUN_DASHBOARD_ENABLED", "true"))
NOTIFY_WEBHOOK_URL = os.getenv("CHAOXUN_NOTIFY_WEBHOOK_URL", "")
NOTIFY_MIN_PRIORITY = os.getenv("CHAOXUN_NOTIFY_MIN_PRIORITY", "高")
BLACKLIST_KEYWORDS = parse_csv_env(
    "CHAOXUN_BLACKLIST_KEYWORDS",
    [
        "lyrics",
        "song",
        "music video",
        "movie",
        "film",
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

EXTERNAL_VALIDATION_ENABLED = parse_bool(
    get_env("CHAOXUN_EXTERNAL_VALIDATION_ENABLED", "CHAOXUN_V2_ENABLED", "true")
)
EXTERNAL_VALIDATION_MAX_KEYWORDS = int(
    get_env("CHAOXUN_EXTERNAL_VALIDATION_MAX_KEYWORDS", "CHAOXUN_V2_MAX_KEYWORDS", "12")
)
EXTERNAL_VALIDATION_REQUEST_TIMEOUT_SECONDS = float(
    get_env(
        "CHAOXUN_EXTERNAL_VALIDATION_REQUEST_TIMEOUT_SECONDS",
        "CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS",
        "8",
    )
)
EXTERNAL_VALIDATION_COMMUNITY_LIMIT = int(
    get_env("CHAOXUN_EXTERNAL_VALIDATION_COMMUNITY_LIMIT", "CHAOXUN_V2_COMMUNITY_LIMIT", "5")
)
EXTERNAL_VALIDATION_SITEMAP_LIMIT = int(
    get_env("CHAOXUN_EXTERNAL_VALIDATION_SITEMAP_LIMIT", "CHAOXUN_V2_SITEMAP_LIMIT", "5")
)

POST_ANALYSIS_ENABLED = parse_bool(os.getenv("CHAOXUN_POST_ANALYSIS_ENABLED", "true"))
POST_ANALYSIS_TOP_N = int(os.getenv("CHAOXUN_POST_ANALYSIS_TOP_N", "60"))
POST_ANALYSIS_METRICS_PATH = os.getenv("CHAOXUN_POST_ANALYSIS_METRICS_PATH", "")

EXTERNAL_VALIDATION_SITEMAP_URLS = parse_csv_env_with_legacy(
    "CHAOXUN_EXTERNAL_VALIDATION_SITEMAP_URLS", "CHAOXUN_V2_SITEMAP_URLS", []
)


def build_ai_client():
    from openai import OpenAI

    if not AI_ENABLED:
        print("AI 分析已关闭，将使用本地保底分析。")
        return None

    if not AI_API_KEY:
        print("未在 .env 文件中检测到 AI_API_KEY，将使用本地保底分析。")
        return None

    return OpenAI(
        api_key=AI_API_KEY,
        base_url=AI_BASE_URL,
        timeout=AI_TIMEOUT_SECONDS,
        max_retries=AI_MAX_RETRIES,
    )
