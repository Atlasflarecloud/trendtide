from ai_analysis import analyze_opportunities
from auto_complete import collect_autocomplete_keywords
from config.settings import (
    AUTOCOMPLETE_LIMIT_PER_SEED,
    SEED_SCAN_LIMIT,
    build_ai_client,
)
from export_list import export_opportunities
from filter_v1 import build_opportunities
from seed_words import get_seed_words
from trend_crawl import collect_rising_trends


def run() -> None:
    seeds = get_seed_words(limit=SEED_SCAN_LIMIT)
    print("观潮需求雷达 V1 / CHAOXUN-V1")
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

    ai_client = build_ai_client()
    analyzed_opportunities = analyze_opportunities(ai_client, opportunities)
    exported_paths = export_opportunities(analyzed_opportunities)

    print("输出完成:")
    for path in exported_paths:
        print(f"- {path}")


if __name__ == "__main__":
    run()
