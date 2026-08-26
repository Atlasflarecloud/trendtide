from ai_analysis import analyze_opportunities
from auto_complete import collect_autocomplete_keywords
from config.settings import (
    AUTOCOMPLETE_LIMIT_PER_SEED,
    SEED_SCAN_LIMIT,
    V2_ENABLED,
    V2_MAX_KEYWORDS,
    build_ai_client,
)
from export_list import export_opportunities
from filter_v1 import build_opportunities
from seed_words import get_seed_words
from trend_crawl import collect_rising_trends


def run() -> None:
    seeds = get_seed_words(limit=SEED_SCAN_LIMIT)
    print("观潮 TrendTide 需求雷达 V2 / CHAOXUN-V2")
    print(f"本次扫描词根数: {len(seeds)}")

    autocomplete_keywords = collect_autocomplete_keywords(
        seeds,
        limit_per_seed=AUTOCOMPLETE_LIMIT_PER_SEED,
    )
    print(f"Google 联想候选词: {len(autocomplete_keywords)}")

    rising_trends = collect_rising_trends(seeds + autocomplete_keywords)
    print(f"Google Trends 7 天 Rising 词: {len(rising_trends)}")

    opportunities = build_opportunities(
        autocomplete_keywords=autocomplete_keywords,
        rising_trends=rising_trends,
    )
    print(f"过滤后的新词机会: {len(opportunities)}")

    if V2_ENABLED:
        from v2_signals import enrich_with_v2_signals

        opportunities = enrich_with_v2_signals(opportunities, max_keywords=V2_MAX_KEYWORDS)
        print(f"V2 外部信号验证完成: {min(len(opportunities), V2_MAX_KEYWORDS)}")

    ai_client = build_ai_client()
    analyzed_opportunities = analyze_opportunities(ai_client, opportunities)
    exported_paths = export_opportunities(analyzed_opportunities)

    print("输出完成:")
    for path in exported_paths:
        print(f"- {path}")


if __name__ == "__main__":
    run()
