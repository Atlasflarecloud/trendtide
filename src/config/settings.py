import os
from collections.abc import Iterable

from dotenv import load_dotenv

load_dotenv()


def parse_csv_env(name: str, default: Iterable[str]) -> list[str]:
    raw_value = os.getenv(name)
    if not raw_value:
        return list(default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


AI_API_KEY = os.getenv("AI_API_KEY")
AI_BASE_URL = os.getenv("AI_BASE_URL", "https://api.deepseek.com")
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")
AI_ENABLED = os.getenv("CHAOXUN_AI_ENABLED", "true").lower() in {"1", "true", "yes", "on"}
AI_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AI_TIMEOUT_SECONDS", "20"))
AI_MAX_RETRIES = int(os.getenv("CHAOXUN_AI_MAX_RETRIES", "1"))
AI_BATCH_SIZE = int(os.getenv("CHAOXUN_AI_BATCH_SIZE", "8"))
AI_ANALYSIS_TOP_N = int(os.getenv("CHAOXUN_AI_ANALYSIS_TOP_N", "60"))

SEED_SCAN_LIMIT = int(os.getenv("CHAOXUN_SEED_LIMIT", "8"))
AUTOCOMPLETE_LIMIT_PER_SEED = int(os.getenv("CHAOXUN_AUTOCOMPLETE_LIMIT", "10"))
AUTOCOMPLETE_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS", "4"))
AUTOCOMPLETE_RETRIES = int(os.getenv("CHAOXUN_AUTOCOMPLETE_RETRIES", "2"))
TREND_GEO = os.getenv("CHAOXUN_TREND_GEO", "US")
TREND_GEOS = parse_csv_env("CHAOXUN_TREND_GEOS", [TREND_GEO])
TREND_TIMEFRAME = os.getenv("CHAOXUN_TREND_TIMEFRAME", "now 7-d")
TREND_SLEEP_SECONDS = float(os.getenv("CHAOXUN_TREND_SLEEP_SECONDS", "1.5"))
MIN_RISING_VALUE = int(os.getenv("CHAOXUN_MIN_RISING_VALUE", "1"))
TRENDS_ENABLED = os.getenv("CHAOXUN_TRENDS_ENABLED", "true").lower() in {"1", "true", "yes", "on"}

HISTORY_DB_PATH = os.getenv("CHAOXUN_HISTORY_DB_PATH", "data/trendtide.sqlite3")
ENABLE_HISTORY = os.getenv("CHAOXUN_HISTORY_ENABLED", "true").lower() in {"1", "true", "yes", "on"}
ENABLE_DASHBOARD = os.getenv("CHAOXUN_DASHBOARD_ENABLED", "true").lower() in {
    "1",
    "true",
    "yes",
    "on",
}
NOTIFY_WEBHOOK_URL = os.getenv("CHAOXUN_NOTIFY_WEBHOOK_URL", "")
NOTIFY_MIN_PRIORITY = os.getenv("CHAOXUN_NOTIFY_MIN_PRIORITY", "高")
BLACKLIST_KEYWORDS = parse_csv_env(
    "CHAOXUN_BLACKLIST_KEYWORDS",
    ["lyrics", "porn", "torrent", "crack", "coupon", "weather", "lottery"],
)
HOTSPOT_KEYWORDS = parse_csv_env(
    "CHAOXUN_HOTSPOT_KEYWORDS",
    [
        "movie",
        "netflix",
        "showtime",
        "celebrity",
        "lawsuit",
        "game score",
        "nyt",
        "exam",
        "election",
    ],
)

V2_ENABLED = os.getenv("CHAOXUN_V2_ENABLED", "false").lower() in {"1", "true", "yes", "on"}
V2_MAX_KEYWORDS = int(os.getenv("CHAOXUN_V2_MAX_KEYWORDS", "12"))
V2_REQUEST_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS", "8"))
V2_COMMUNITY_LIMIT = int(os.getenv("CHAOXUN_V2_COMMUNITY_LIMIT", "5"))
V2_SITEMAP_LIMIT = int(os.getenv("CHAOXUN_V2_SITEMAP_LIMIT", "5"))

POST_ANALYSIS_ENABLED = os.getenv("CHAOXUN_POST_ANALYSIS_ENABLED", "true").lower() in {
    "1",
    "true",
    "yes",
    "on",
}
POST_ANALYSIS_TOP_N = int(os.getenv("CHAOXUN_POST_ANALYSIS_TOP_N", "60"))
POST_ANALYSIS_METRICS_PATH = os.getenv("CHAOXUN_POST_ANALYSIS_METRICS_PATH", "")

V2_SITEMAP_URLS = parse_csv_env("CHAOXUN_V2_SITEMAP_URLS", [])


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
