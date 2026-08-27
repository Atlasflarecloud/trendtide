from pathlib import Path

from ai_analysis import analyze_opportunities
from analyze_report import analyze_report_file
from auto_complete import collect_autocomplete_keywords
from config.settings import (
    AUTOCOMPLETE_LIMIT_PER_SEED,
    ENABLE_DASHBOARD,
    ENABLE_HISTORY,
    POST_ANALYSIS_ENABLED,
    POST_ANALYSIS_METRICS_PATH,
    HISTORY_DB_PATH,
    SEED_SCAN_LIMIT,
    V2_ENABLED,
    V2_MAX_KEYWORDS,
    build_ai_client,
)
from dashboard import export_dashboard
from export_list import export_opportunities
from filter_v1 import build_autocomplete_opportunities, build_opportunities
from history_store import HistoryStore
from notifier import send_notification
from rules import apply_quality_rules
from seed_words import get_seed_words
from trend_crawl import collect_rising_trends


def run() -> None:
    seeds = get_seed_words(limit=SEED_SCAN_LIMIT)
    print("观潮 TrendTide 机会工作台 / CHAOXUN-V3")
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
    if not opportunities:
        print("Google Trends 本轮没有返回结果，启用联想词回退机会集。")
        opportunities = build_autocomplete_opportunities(autocomplete_keywords)
    opportunities = apply_quality_rules(opportunities)
    print(f"过滤后的新词机会: {len(opportunities)}")

    history_store = HistoryStore(HISTORY_DB_PATH) if ENABLE_HISTORY else None
    if history_store is not None:
        opportunities = history_store.hydrate(opportunities)

    if V2_ENABLED:
        from v2_signals import enrich_with_v2_signals

        opportunities = enrich_with_v2_signals(opportunities, max_keywords=V2_MAX_KEYWORDS)
        print(f"V2 外部信号验证完成: {min(len(opportunities), V2_MAX_KEYWORDS)}")

    ai_client = build_ai_client()
    analyzed_opportunities = analyze_opportunities(ai_client, opportunities)

    if history_store is not None:
        history_store.upsert(analyzed_opportunities)
        history_store.close()

    exported_paths = export_opportunities(analyzed_opportunities)
    if ENABLE_DASHBOARD and exported_paths:
        dashboard_path = export_dashboard(exported_paths[0].parent, analyzed_opportunities)
        exported_paths.append(dashboard_path)

    analysis_paths: list[Path] = []
    if POST_ANALYSIS_ENABLED and exported_paths:
        report_candidates = [path for path in exported_paths if path.suffix.lower() in {".csv", ".xlsx"}]
        report_path = next((path for path in report_candidates if path.suffix.lower() == ".csv"), report_candidates[0] if report_candidates else None)
        if report_path is not None:
            metrics_path = Path(POST_ANALYSIS_METRICS_PATH) if POST_ANALYSIS_METRICS_PATH else None
            md_path, json_path = analyze_report_file(
                report_path,
                client=ai_client,
                metrics_path=metrics_path,
                output_dir=report_path.parent,
            )
            analysis_paths.extend([md_path, json_path])
            print("二次分析完成:")
            for path in analysis_paths:
                print(f"- {path}")

    send_notification(analyzed_opportunities)

    print("输出完成:")
    for path in exported_paths:
        print(f"- {path}")


if __name__ == "__main__":
    run()
