"""Google Trends 7-day Rising crawler."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass

from trendtide.config.settings import (
    TREND_429_COOLDOWN_SECONDS,
    TREND_GEOS,
    TREND_REQUEST_BACKOFF_FACTOR,
    TREND_REQUEST_RETRIES,
    TREND_SLEEP_SECONDS,
    TREND_TIMEFRAME,
    TRENDS_ENABLED,
)


@dataclass(slots=True)
class RisingTrend:
    keyword: str
    source_query: str
    rising_value: int | str
    heat: str
    countries: list[str]


def normalize_rising_value(value) -> int | str:
    if isinstance(value, str) and value.lower() == "breakout":
        return "Breakout"
    try:
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return 0
        return int(value)
    except (TypeError, ValueError):
        return 0


def _is_rate_limit_error(exc: Exception) -> bool:
    name = type(exc).__name__.lower()
    text = str(exc).lower()
    return "429" in text or "too many requests" in text or "ratelimit" in name or "too_many" in name


def _patch_retry_compat() -> None:
    try:
        from requests.packages.urllib3.util.retry import Retry
    except Exception:
        return

    if getattr(Retry, "_chaoxun_patched", False):
        return

    original_init = Retry.__init__

    def patched_init(self, *args, **kwargs):
        if "method_whitelist" in kwargs and "allowed_methods" not in kwargs:
            kwargs["allowed_methods"] = kwargs.pop("method_whitelist")
        return original_init(self, *args, **kwargs)

    Retry.__init__ = patched_init
    Retry._chaoxun_patched = True


def collect_rising_trends(
    keywords: list[str],
    *,
    batch_size: int = 5,
    geos: list[str] | None = None,
) -> list[RisingTrend]:
    if not TRENDS_ENABLED:
        print("Trends 已关闭，将跳过 Google Trends 采集。")
        return []

    try:
        _patch_retry_compat()
        from pytrends.request import TrendReq
    except ImportError:
        print("未安装 pytrends，跳过 Trends 采集。请先运行 uv sync。")
        return []

    requests_args = {
        "headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/128.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }
    }

    try:
        pytrends = TrendReq(
            hl="en-US",
            tz=0,
            retries=TREND_REQUEST_RETRIES,
            backoff_factor=TREND_REQUEST_BACKOFF_FACTOR,
            requests_args=requests_args,
        )
    except Exception as exc:
        print(f"Google Trends 初始化失败，跳过本轮采集: {exc}")
        return []

    trends: dict[str, RisingTrend] = {}

    active_geos = geos or TREND_GEOS
    for geo in active_geos:
        for index in range(0, len(keywords), batch_size):
            batch = keywords[index : index + batch_size]
            if not batch:
                continue

            try:
                pytrends.build_payload(batch, timeframe=TREND_TIMEFRAME, geo=geo)
                related = pytrends.related_queries()
            except Exception as exc:
                print(f"Trends 采集失败: geo={geo}, batch={batch} -> {exc}")
                if _is_rate_limit_error(exc):
                    print(
                        f"Trends 命中 429，暂停 geo={geo} {TREND_429_COOLDOWN_SECONDS:.0f} 秒后切换下一个地区。"
                    )
                    time.sleep(TREND_429_COOLDOWN_SECONDS)
                    break
                time.sleep(TREND_SLEEP_SECONDS)
                continue

            for source_query, result in related.items():
                rising = result.get("rising") if isinstance(result, dict) else None
                if rising is None:
                    continue

                for _, row in rising.iterrows():
                    keyword = str(row.get("query", "")).strip().lower()
                    if not keyword:
                        continue
                    rising_value = normalize_rising_value(row.get("value"))
                    if keyword in trends:
                        if geo not in trends[keyword].countries:
                            trends[keyword].countries.append(geo)
                        continue
                    trends[keyword] = RisingTrend(
                        keyword=keyword,
                        source_query=source_query,
                        rising_value=rising_value,
                        heat=str(rising_value),
                        countries=[geo],
                    )

            time.sleep(TREND_SLEEP_SECONDS)

    return list(trends.values())
