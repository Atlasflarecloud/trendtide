"""TrendTide V4 minimalist nightly pipeline."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from trendtide.config.settings import (
    AUTOCOMPLETE_LIMIT_PER_SEED,
    CACHE_PATH,
    REPORT_TOP_N,
    SEED_SCAN_LIMIT,
    TREND_GEOS,
    TREND_TIMEFRAME,
)
from trendtide.core.auto_complete import collect_autocomplete_keywords
from trendtide.core.cleaning import apply_data_cleaning
from trendtide.core.filter_v1 import (
    Opportunity,
    build_autocomplete_opportunities,
    build_opportunities,
)
from trendtide.core.rules import apply_quality_rules
from trendtide.core.seed_words import get_seed_words
from trendtide.core.seo_metrics import KeywordSeoMetrics
from trendtide.core.seo_metrics_csv import load_seo_metrics_csv, normalize_keyword
from trendtide.core.trend_crawl import RisingTrend, collect_rising_trends
from trendtide.output.export_list import export_opportunities


@dataclass(slots=True)
class PipelineResult:
    exported_paths: list[Path]


class RunCache:
    """Small JSON checkpoint store keyed by seed word."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.data = self._load()

    def _load(self) -> dict:
        if not self.path.exists():
            return {"seeds": {}}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {"seeds": {}}
        if not isinstance(data, dict):
            return {"seeds": {}}
        data.setdefault("seeds", {})
        return data

    def get_seed(
        self,
        seed: str,
        *,
        trend_geos: list[str],
        trend_timeframe: str,
    ) -> dict | None:
        cached = self.data["seeds"].get(seed)
        if not isinstance(cached, dict) or not cached.get("complete"):
            return None
        if cached.get("trend_geos") != sorted(set(trend_geos)):
            return None
        if cached.get("trend_timeframe") != trend_timeframe:
            return None
        return cached

    def save_seed(
        self,
        seed: str,
        *,
        autocomplete_keywords: list[str],
        rising_trends: list[RisingTrend],
        trend_geos: list[str],
        trend_timeframe: str,
    ) -> None:
        self.data["seeds"][seed] = {
            "complete": True,
            "trend_geos": sorted(set(trend_geos)),
            "trend_timeframe": trend_timeframe,
            "autocomplete_keywords": autocomplete_keywords,
            "rising_trends": [asdict(item) for item in rising_trends],
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")


def _load_cached_rising_trends(rows: list[dict]) -> list[RisingTrend]:
    trends: list[RisingTrend] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        try:
            trends.append(
                RisingTrend(
                    keyword=str(row["keyword"]),
                    source_query=str(row.get("source_query", "")),
                    rising_value=row.get("rising_value", 0),
                    heat=str(row.get("heat", row.get("rising_value", ""))),
                    countries=list(row.get("countries", [])),
                )
            )
        except KeyError:
            continue
    return trends


def collect_candidates_with_cache(
    seeds: list[str],
    *,
    trend_geos: list[str],
    cache: RunCache,
) -> tuple[list[str], list[RisingTrend]]:
    autocomplete_keywords: list[str] = []
    rising_trends: list[RisingTrend] = []

    for index, seed in enumerate(seeds, start=1):
        cached = cache.get_seed(
            seed,
            trend_geos=trend_geos,
            trend_timeframe=TREND_TIMEFRAME,
        )
        if cached is not None:
            print(f"[{index}/{len(seeds)}] 跳过已完成词根: {seed}")
            autocomplete_keywords.extend(cached.get("autocomplete_keywords", []))
            rising_trends.extend(_load_cached_rising_trends(cached.get("rising_trends", [])))
            continue

        print(f"[{index}/{len(seeds)}] 采集词根: {seed}")
        seed_autocomplete = collect_autocomplete_keywords(
            [seed],
            limit_per_seed=AUTOCOMPLETE_LIMIT_PER_SEED,
        )
        seed_trends = collect_rising_trends([seed, *seed_autocomplete], geos=trend_geos)
        cache.save_seed(
            seed,
            autocomplete_keywords=seed_autocomplete,
            rising_trends=seed_trends,
            trend_geos=trend_geos,
            trend_timeframe=TREND_TIMEFRAME,
        )
        autocomplete_keywords.extend(seed_autocomplete)
        rising_trends.extend(seed_trends)

    return list(dict.fromkeys(autocomplete_keywords)), rising_trends


def collect_opportunities(*, trend_geos: list[str] | None = None, trend_region: str = "") -> list:
    active_geos = trend_geos or TREND_GEOS
    seeds = get_seed_words(limit=SEED_SCAN_LIMIT)
    cache = RunCache(CACHE_PATH)

    print("TrendTide V4 / 个人极简长尾狙击枪")
    print(f"词根数: {len(seeds)} | GEO: {', '.join(active_geos)} | 缓存: {CACHE_PATH}")

    autocomplete_keywords, rising_trends = collect_candidates_with_cache(
        seeds,
        trend_geos=active_geos,
        cache=cache,
    )
    print(f"Google 联想候选词: {len(autocomplete_keywords)}")
    print(f"Google Trends Rising 词: {len(rising_trends)}")

    opportunities = build_opportunities(
        autocomplete_keywords=autocomplete_keywords,
        rising_trends=rising_trends,
        trend_region=trend_region or ",".join(active_geos),
    )
    if not opportunities:
        print("Trends 本轮没有返回可用结果，启用联想词回退机会集。")
        opportunities = build_autocomplete_opportunities(autocomplete_keywords)
        for opportunity in opportunities:
            opportunity.trend_region = trend_region or "autocomplete"
            opportunity.main_countries = active_geos

    opportunities = apply_quality_rules(apply_data_cleaning(opportunities))
    opportunities = sorted(
        opportunities,
        key=lambda item: (-item.opportunity_score, item.keyword),
    )
    print(f"规则粗筛后的工具词机会: {len(opportunities)}")
    return opportunities


SEO_CANDIDATE_LIMIT = 10
MAX_CANDIDATES_PER_SOURCE = 2


def select_candidate_pool(
    opportunities: list[Opportunity],
    *,
    limit: int = SEO_CANDIDATE_LIMIT,
) -> list[Opportunity]:
    """Keep the strongest candidates without letting one seed dominate."""
    selected: list[Opportunity] = []
    deferred: list[Opportunity] = []
    source_counts: dict[str, int] = {}

    for opportunity in opportunities:
        source = opportunity.source_query or (
            opportunity.source_queries[0] if opportunity.source_queries else opportunity.keyword
        )
        group = normalize_keyword(source)
        if source_counts.get(group, 0) >= MAX_CANDIDATES_PER_SOURCE:
            deferred.append(opportunity)
            continue
        selected.append(opportunity)
        source_counts[group] = source_counts.get(group, 0) + 1
        if len(selected) == limit:
            return selected

    for opportunity in deferred:
        selected.append(opportunity)
        if len(selected) == limit:
            break
    return selected


def apply_seo_metrics(
    opportunities: list[Opportunity],
    metrics_by_keyword: dict[str, KeywordSeoMetrics] | None = None,
) -> tuple[list[Opportunity], int]:
    available = metrics_by_keyword or {}
    matched = 0

    for opportunity in opportunities:
        metric = available.get(normalize_keyword(opportunity.keyword))
        if metric is None:
            metric = KeywordSeoMetrics(keyword=opportunity.keyword)
        else:
            matched += 1
        opportunity.seo_metrics = metric

    if metrics_by_keyword is None:
        return opportunities, matched

    return (
        sorted(
            opportunities,
            key=lambda item: (
                item.seo_metrics.decision_rank if item.seo_metrics else 2,
                -item.opportunity_score,
                item.keyword,
            ),
        ),
        matched,
    )


def run_pipeline(
    *,
    trend_geos: list[str] | None = None,
    trend_region: str = "",
    seo_metrics_path: str | Path | None = None,
) -> PipelineResult:
    active_geos = trend_geos or TREND_GEOS
    opportunities = collect_opportunities(trend_geos=active_geos, trend_region=trend_region)
    candidate_pool = select_candidate_pool(opportunities)
    metrics_by_keyword = load_seo_metrics_csv(seo_metrics_path) if seo_metrics_path else None
    ranked_targets, matched_metrics = apply_seo_metrics(candidate_pool, metrics_by_keyword)
    if seo_metrics_path:
        print(f"SEO 指标匹配: {matched_metrics}/{len(candidate_pool)} | 来源: {seo_metrics_path}")
    final_items = ranked_targets[:REPORT_TOP_N]
    exported_paths = export_opportunities(
        final_items,
        trend_geos=active_geos,
        seo_candidate_pool=ranked_targets,
        imported_metrics=metrics_by_keyword,
    )

    print("输出完成:")
    for path in exported_paths:
        print(f"- {path}")

    return PipelineResult(exported_paths=exported_paths)
