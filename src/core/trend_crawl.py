"""Google Trends 7-day Rising crawler."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass

from config.settings import TREND_GEOS, TREND_SLEEP_SECONDS, TREND_TIMEFRAME, TRENDS_ENABLED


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


def collect_rising_trends(keywords: list[str], *, batch_size: int = 5) -> list[RisingTrend]:
    if not TRENDS_ENABLED:
        print("Trends 已关闭，将跳过 Google Trends 采集。")
        return []

    try:
        from pytrends.request import TrendReq
    except ImportError:
        print("未安装 pytrends，跳过 Trends 采集。请先运行 uv sync。")
        return []

    try:
        pytrends = TrendReq(hl="en-US", tz=0)
    except Exception as exc:
        print(f"Google Trends 初始化失败，跳过本轮采集: {exc}")
        return []

    trends: dict[str, RisingTrend] = {}

    for geo in TREND_GEOS:
        for index in range(0, len(keywords), batch_size):
            batch = keywords[index : index + batch_size]
            if not batch:
                continue

            try:
                pytrends.build_payload(batch, timeframe=TREND_TIMEFRAME, geo=geo)
                related = pytrends.related_queries()
            except Exception as exc:
                print(f"Trends 采集失败: geo={geo}, batch={batch} -> {exc}")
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
