"""TrendTide end-to-end pipeline orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config.settings import (
    AUTOCOMPLETE_LIMIT_PER_SEED,
    ENABLE_DASHBOARD,
    ENABLE_HISTORY,
    EXTERNAL_VALIDATION_ENABLED,
    EXTERNAL_VALIDATION_MAX_KEYWORDS,
    HISTORY_DB_PATH,
    POST_ANALYSIS_ENABLED,
    POST_ANALYSIS_METRICS_PATH,
    SEED_SCAN_LIMIT,
    TREND_GEOS,
    build_ai_client,
)
from core.auto_complete import collect_autocomplete_keywords
from core.cleaning import apply_data_cleaning
from core.filter_v1 import build_autocomplete_opportunities, build_opportunities
from core.rules import apply_quality_rules
from core.seed_words import get_seed_words
from core.trend_crawl import collect_rising_trends
from output.artifacts import resolve_analysis_output_dir
from output.dashboard import export_dashboard
from output.export_list import export_opportunities
from services.ai_analysis import analyze_opportunities
from services.notifier import send_notification
from services.report_analyzer import analyze_report_file
from services.v2_signals import enrich_with_v2_signals
from storage.history_store import HistoryStore


@dataclass(slots=True)
class PipelineResult:
    exported_paths: list[Path]
    analysis_paths: list[Path]


def collect_opportunities(*, trend_geos: list[str] | None = None, trend_region: str = "") -> list:
    seeds = get_seed_words(limit=SEED_SCAN_LIMIT)
    print("观潮 TrendTide 机会工作台 / CHAOXUN-V3")
    print(f"本次扫描词根数: {len(seeds)}")

    autocomplete_keywords = collect_autocomplete_keywords(
        seeds,
        limit_per_seed=AUTOCOMPLETE_LIMIT_PER_SEED,
    )
    print(f"Google 联想候选词: {len(autocomplete_keywords)}")

    rising_trends = collect_rising_trends(seeds + autocomplete_keywords, geos=trend_geos)
    print(f"Google Trends 7 天 Rising 词: {len(rising_trends)}")

    opportunities = build_opportunities(
        autocomplete_keywords=autocomplete_keywords,
        rising_trends=rising_trends,
        trend_region=trend_region,
    )
    if not opportunities:
        print("Google Trends 本轮没有返回结果，启用联想词回退机会集。")
        opportunities = build_autocomplete_opportunities(autocomplete_keywords)
        for opportunity in opportunities:
            opportunity.trend_region = trend_region or "autocomplete"
            if trend_geos:
                opportunity.main_countries = list(trend_geos)

    opportunities = apply_data_cleaning(opportunities)
    print(f"清洗后的新词机会: {len(opportunities)}")
    opportunities = apply_quality_rules(opportunities)
    print(f"过滤后的新词机会: {len(opportunities)}")
    return opportunities


def hydrate_history(opportunities: list) -> tuple[list, HistoryStore | None]:
    history_store = HistoryStore(HISTORY_DB_PATH) if ENABLE_HISTORY else None
    if history_store is not None:
        opportunities = history_store.hydrate(opportunities)
    return opportunities, history_store


def enrich_external_signals(opportunities: list) -> list:
    if not EXTERNAL_VALIDATION_ENABLED:
        return opportunities

    enriched = enrich_with_v2_signals(opportunities, max_keywords=EXTERNAL_VALIDATION_MAX_KEYWORDS)
    print(f"外部信号验证完成: {min(len(enriched), EXTERNAL_VALIDATION_MAX_KEYWORDS)}")
    return enriched


def analyze_opportunity_batch(opportunities: list, ai_client) -> list:
    return analyze_opportunities(ai_client, opportunities)


def persist_history(history_store: HistoryStore | None, opportunities: list) -> None:
    if history_store is None:
        return
    history_store.upsert(opportunities)
    history_store.close()


def export_results(opportunities: list, ai_client) -> tuple[list[Path], list[Path]]:
    exported_paths = export_opportunities(opportunities)
    if ENABLE_DASHBOARD and exported_paths:
        dashboard_path = export_dashboard(exported_paths[0].parent, opportunities)
        exported_paths.append(dashboard_path)

    analysis_paths: list[Path] = []
    if POST_ANALYSIS_ENABLED and exported_paths:
        report_candidates = [
            path for path in exported_paths if path.suffix.lower() in {".csv", ".xlsx"}
        ]
        report_path = next(
            (path for path in report_candidates if path.suffix.lower() == ".csv"),
            report_candidates[0] if report_candidates else None,
        )
        if report_path is not None:
            metrics_path = Path(POST_ANALYSIS_METRICS_PATH) if POST_ANALYSIS_METRICS_PATH else None
            md_path, json_path = analyze_report_file(
                report_path,
                client=ai_client,
                metrics_path=metrics_path,
                output_dir=resolve_analysis_output_dir(report_path),
            )
            analysis_paths.extend([md_path, json_path])
            print("二次分析完成:")
            for path in analysis_paths:
                print(f"- {path}")

    return exported_paths, analysis_paths


def run_pipeline(*, trend_geos: list[str] | None = None, trend_region: str = "") -> PipelineResult:
    opportunities = collect_opportunities(trend_geos=trend_geos, trend_region=trend_region)
    opportunities, history_store = hydrate_history(opportunities)
    opportunities = enrich_external_signals(opportunities)
    ai_client = build_ai_client()
    analyzed_opportunities = analyze_opportunity_batch(opportunities, ai_client)
    persist_history(history_store, analyzed_opportunities)
    exported_paths, analysis_paths = export_results(analyzed_opportunities, ai_client)
    send_notification(analyzed_opportunities)

    print("输出完成:")
    for path in exported_paths:
        print(f"- {path}")

    return PipelineResult(exported_paths=exported_paths, analysis_paths=analysis_paths)
