"""CHAOXUN-V1 opportunity filtering rules."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from urllib.parse import quote_plus

from config.settings import MIN_RISING_VALUE
from core.trend_crawl import RisingTrend


@dataclass(slots=True)
class Opportunity:
    keyword: str
    heat_growth: int | str
    main_countries: list[str]
    is_new_word: str
    source_query: str = ""
    source_queries: list[str] = field(default_factory=list)
    opportunity_score: int = 0
    search_intent: str = ""
    demand_explanation: str = ""
    risk: str = ""
    landing_suggestion: str = ""
    validation_action: str = ""
    monetization: str = ""
    domain_check_url: str = ""
    trends_url: str = ""
    community_signal_score: int = 0
    community_evidence: list[dict] | None = None
    sitemap_signal_score: int = 0
    sitemap_evidence: list[dict] | None = None
    first_seen_at: str = ""
    last_seen_at: str = ""
    seen_count: int = 0
    status: str = "待验证"
    notes: str = ""
    hotspot_flags: list[str] | None = None
    hotspot_risk_score: int = 0
    cleanup_flags: list[str] | None = None
    cleanup_risk_score: int = 0
    priority: str = "中"
    source: str = "google_trends_rising"
    trend_region: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def is_valid_rising(value: int | str) -> bool:
    if isinstance(value, str):
        return value.lower() == "breakout"
    return value >= MIN_RISING_VALUE


def score_heat_growth(value: int | str) -> int:
    if isinstance(value, str) and value.lower() == "breakout":
        return 60
    return min(int(value) // 500, 50)


def rising_sort_value(value: int | str) -> int:
    if isinstance(value, str) and value.lower() == "breakout":
        return 10_000
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def infer_search_intent(keyword: str) -> str:
    lowered = keyword.lower()
    if is_brand_navigation_keyword(lowered):
        return "品牌导航型"
    if any(
        token in lowered
        for token in [
            "checker",
            "generator",
            "converter",
            "calculator",
            "downloader",
            "solver",
            "formatter",
            "validator",
            "extractor",
            "humanizer",
            "translator",
            "summarizer",
            "parser",
            "scanner",
            "analyzer",
            "editor",
            "planner",
            "compressor",
        ]
    ):
        return "工具型"
    if any(token in lowered for token in ["how to", "guide", "tutorial", "example", "template"]):
        return "内容型"
    if any(token in lowered for token in ["best", "alternative", "vs", "review"]):
        return "比较决策型"
    return "信息探索型"


BRAND_BLOCKLIST = {
    "openai",
    "chatgpt",
    "gpt",
    "gemini",
    "sora",
    "claude",
    "anthropic",
    "perplexity",
    "deepseek",
    "midjourney",
    "copilot",
    "canva",
    "figma",
    "notion",
    "jasper",
    "writesonic",
    "elevenlabs",
    "runway",
    "capcut",
    "dalle",
    "adobe",
    "microsoft",
    "google",
    "apple",
    "meta",
    "tiktok",
    "youtube",
    "netflix",
    "amazon",
    "mistral",
    "hugging face",
    "huggingface",
}

DOMAIN_SUFFIXES = {"com", "net", "io", "co", "ai", "app", "dev", "site", "tech"}

TOOL_INTENT_TOKENS = {
    "calculator",
    "converter",
    "formatter",
    "generator",
    "checker",
    "validator",
    "extractor",
    "humanizer",
    "solver",
    "translator",
    "summarizer",
    "parser",
    "scanner",
    "analyzer",
    "editor",
    "planner",
    "compressor",
    "downloader",
    "converter",
    "lookup",
    "compare",
    "compare",
    "ratio",
    "budget",
    "tax",
    "salary",
    "mortgage",
    "loan",
    "roi",
    "margin",
    "vat",
    "age",
    "calorie",
    "investment",
    "amortization",
    "profit",
    "debt",
    "grade",
    "scientific",
    "unit",
    "currency",
    "password",
    "email",
    "json",
    "csv",
    "yaml",
    "xml",
    "pdf",
    "image",
    "qr",
}


def is_brand_navigation_keyword(keyword: str) -> bool:
    lowered = keyword.lower().strip()
    if not lowered:
        return False
    return any(
        brand == lowered
        or lowered.startswith(f"{brand} ")
        or lowered.endswith(f" {brand}")
        or f" {brand} " in lowered
        for brand in BRAND_BLOCKLIST
    )


def looks_domain_like(keyword: str) -> bool:
    lowered = keyword.lower().strip()
    if not lowered:
        return True
    if "." in lowered:
        return True
    parts = lowered.split()
    if len(parts) >= 2 and parts[-1] in DOMAIN_SUFFIXES:
        return True
    if len(parts) == 1 and re.fullmatch(r"[a-z0-9-]{2,}", lowered):
        return lowered not in TOOL_INTENT_TOKENS
    return False


def contains_tool_intent(keyword: str) -> bool:
    lowered = keyword.lower()
    return any(token in lowered for token in TOOL_INTENT_TOKENS)


def is_low_value_keyword(keyword: str) -> bool:
    lowered = keyword.lower().strip()
    if not lowered:
        return True
    if is_brand_navigation_keyword(lowered):
        return True
    if looks_domain_like(lowered):
        return True
    if any(token in lowered for token in ["free", "no login", "without login", "crack", "torrent"]):
        return True
    if not contains_tool_intent(lowered):
        return True
    return False


def build_domain_check_url(keyword: str) -> str:
    compact_name = "".join(ch for ch in keyword.lower() if ch.isalnum())
    return f"https://namebeta.com/search/{compact_name}.com"


def build_trends_url(keyword: str) -> str:
    return f"https://trends.google.com/trends/explore?date=now%207-d&q={quote_plus(keyword)}"


def calculate_opportunity_score(trend: RisingTrend, is_from_new_signal: bool, intent: str) -> int:
    score = score_heat_growth(trend.rising_value)
    if is_from_new_signal:
        score += 25
    if intent == "工具型":
        score += 15
    elif intent == "比较决策型":
        score += 10
    elif intent == "内容型":
        score += 8
    elif intent == "品牌导航型":
        score -= 40
    return min(score, 100)


def priority_from_score(score: int) -> str:
    if score >= 75:
        return "高"
    if score >= 45:
        return "中"
    return "低"


def build_opportunities(
    *,
    autocomplete_keywords: list[str],
    rising_trends: list[RisingTrend],
    trend_region: str = "",
) -> list[Opportunity]:
    autocomplete_set = {keyword.lower() for keyword in autocomplete_keywords}
    opportunities: dict[str, Opportunity] = {}

    for trend in rising_trends:
        if not is_valid_rising(trend.rising_value):
            continue
        if is_low_value_keyword(trend.keyword):
            continue

        is_from_new_signal = (
            trend.keyword in autocomplete_set or trend.source_query.lower() in autocomplete_set
        )
        existing = opportunities.get(trend.keyword)
        if existing is not None:
            if trend.source_query and trend.source_query not in existing.source_queries:
                existing.source_queries.append(trend.source_query)
            if trend.source_query and not existing.source_query:
                existing.source_query = trend.source_query
            for country in trend.countries:
                if country not in existing.main_countries:
                    existing.main_countries.append(country)
            if rising_sort_value(trend.rising_value) > rising_sort_value(existing.heat_growth):
                existing.heat_growth = trend.rising_value
            if is_from_new_signal and existing.is_new_word != "3个月内飙升新词机会":
                existing.is_new_word = "3个月内飙升新词机会"
            continue

        new_word_label = "3个月内飙升新词机会" if is_from_new_signal else "7天Rising候选新词"
        search_intent = infer_search_intent(trend.keyword)
        opportunity_score = calculate_opportunity_score(trend, is_from_new_signal, search_intent)

        opportunities[trend.keyword] = Opportunity(
            keyword=trend.keyword,
            heat_growth=trend.rising_value,
            main_countries=trend.countries,
            is_new_word=new_word_label,
            source_query=trend.source_query,
            source_queries=[trend.source_query] if trend.source_query else [],
            opportunity_score=opportunity_score,
            search_intent=search_intent,
            domain_check_url=build_domain_check_url(trend.keyword),
            trends_url=build_trends_url(trend.keyword),
            priority=priority_from_score(opportunity_score),
            trend_region=trend_region,
        )

    return sorted(
        opportunities.values(),
        key=lambda item: (
            item.opportunity_score,
            rising_sort_value(item.heat_growth),
        ),
        reverse=True,
    )


def build_autocomplete_opportunities(autocomplete_keywords: list[str]) -> list[Opportunity]:
    opportunities: dict[str, Opportunity] = {}

    for keyword in autocomplete_keywords:
        normalized = keyword.strip().lower()
        if not normalized:
            continue
        if is_low_value_keyword(normalized):
            continue

        search_intent = infer_search_intent(normalized)
        opportunity_score = 8
        if search_intent == "工具型":
            opportunity_score = 16
        elif search_intent == "比较决策型":
            opportunity_score = 12
        elif search_intent == "内容型":
            opportunity_score = 10
        elif search_intent == "品牌导航型":
            opportunity_score = 0

        opportunities[normalized] = Opportunity(
            keyword=normalized,
            heat_growth=0,
            main_countries=[],
            is_new_word="Google 联想候选词",
            source_query=normalized,
            opportunity_score=opportunity_score,
            search_intent=search_intent,
            domain_check_url=build_domain_check_url(normalized),
            trends_url=build_trends_url(normalized),
            priority=priority_from_score(opportunity_score),
            trend_region="autocomplete",
        )

    return sorted(opportunities.values(), key=lambda item: item.opportunity_score, reverse=True)
