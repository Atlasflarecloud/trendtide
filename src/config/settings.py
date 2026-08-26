import os
from typing import Iterable

from dotenv import load_dotenv


load_dotenv()

AI_API_KEY = os.getenv("AI_API_KEY")
AI_BASE_URL = os.getenv("AI_BASE_URL", "https://api.deepseek.com")
AI_MODEL = os.getenv("AI_MODEL", "deepseek-chat")
AI_ENABLED = os.getenv("CHAOXUN_AI_ENABLED", "true").lower() in {"1", "true", "yes", "on"}
AI_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AI_TIMEOUT_SECONDS", "20"))
AI_MAX_RETRIES = int(os.getenv("CHAOXUN_AI_MAX_RETRIES", "1"))
AI_BATCH_SIZE = int(os.getenv("CHAOXUN_AI_BATCH_SIZE", "8"))

SEED_SCAN_LIMIT = int(os.getenv("CHAOXUN_SEED_LIMIT", "8"))
AUTOCOMPLETE_LIMIT_PER_SEED = int(os.getenv("CHAOXUN_AUTOCOMPLETE_LIMIT", "10"))
AUTOCOMPLETE_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS", "4"))
AUTOCOMPLETE_RETRIES = int(os.getenv("CHAOXUN_AUTOCOMPLETE_RETRIES", "2"))
TREND_GEO = os.getenv("CHAOXUN_TREND_GEO", "US")
TREND_TIMEFRAME = os.getenv("CHAOXUN_TREND_TIMEFRAME", "now 7-d")
TREND_SLEEP_SECONDS = float(os.getenv("CHAOXUN_TREND_SLEEP_SECONDS", "1.5"))
MIN_RISING_VALUE = int(os.getenv("CHAOXUN_MIN_RISING_VALUE", "1"))

V2_ENABLED = os.getenv("CHAOXUN_V2_ENABLED", "false").lower() in {"1", "true", "yes", "on"}
V2_MAX_KEYWORDS = int(os.getenv("CHAOXUN_V2_MAX_KEYWORDS", "12"))
V2_REQUEST_TIMEOUT_SECONDS = float(os.getenv("CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS", "8"))
V2_COMMUNITY_LIMIT = int(os.getenv("CHAOXUN_V2_COMMUNITY_LIMIT", "5"))
V2_SITEMAP_LIMIT = int(os.getenv("CHAOXUN_V2_SITEMAP_LIMIT", "5"))


def parse_csv_env(name: str, default: Iterable[str]) -> list[str]:
    raw_value = os.getenv(name)
    if not raw_value:
        return list(default)
    return [item.strip() for item in raw_value.split(",") if item.strip()]


V2_REDDIT_SUBREDDITS = parse_csv_env(
    "CHAOXUN_V2_REDDIT_SUBREDDITS",
    ["SideProject", "MicroSaaS", "SaaS", "indiehackers", "EntrepreneurRideAlong"],
)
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
