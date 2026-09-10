"""Opportunity data cleaning for TrendTide."""

from __future__ import annotations

import re

from trendtide.config.settings import BLACKLIST_KEYWORDS, HOTSPOT_KEYWORDS
from trendtide.core.filter_v1 import Opportunity, is_low_value_keyword, priority_from_score
from trendtide.core.keyword_matching import compile_keyword_patterns, matches_any_keyword

DROP_PATTERNS = {
    "answer_key": [
        r"\banswer key\b",
        r"\banswers?\b",
    ],
    "episode_noise": [
        r"\bep(?:isode)?\s*\d+\b",
        r"\bseason\s*\d+\b",
        r"\bchapter\s*\d+\b",
        r"\blevel\s*\d+\b",
        r"\brecap\b",
        r"\bending explained\b",
    ],
    "date_noise": [
        r"\bwordle\s*\d+\b",
        r"\b20\d{2}\b",
        r"\b19\d{2}\b",
    ],
}

PENALTY_PATTERNS = {
    "local_intent": [
        r"\bnear me\b",
        r"\bopen now\b",
        r"\bopening hours\b",
        r"\bin my area\b",
    ],
    "download_intent": [
        r"\bapk\b",
        r"\bdownload\b",
        r"\binstall\b",
    ],
    "content_noise": [
        r"\bwiki\b",
        r"\bmeaning\b",
        r"\bdefinition\b",
        r"\bfull guide\b",
    ],
}

SINGLE_TOKEN_BRANDLIKE_MIN_LENGTH = 6
COMPILED_BLACKLIST = compile_keyword_patterns(BLACKLIST_KEYWORDS)
COMPILED_HOTSPOTS = compile_keyword_patterns(HOTSPOT_KEYWORDS)


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def match_patterns(keyword: str, patterns: dict[str, list[str]]) -> list[str]:
    hits: list[str] = []
    for label, items in patterns.items():
        if any(re.search(pattern, keyword) for pattern in items):
            hits.append(label)
    return hits


def detect_cleanup_flags(keyword: str) -> list[str]:
    flags = match_patterns(keyword, DROP_PATTERNS)
    flags.extend(match_patterns(keyword, PENALTY_PATTERNS))
    if matches_any_keyword(keyword, COMPILED_BLACKLIST):
        flags.append("hard_blacklist")
    if matches_any_keyword(keyword, COMPILED_HOTSPOTS):
        flags.append("hotspot")
    if len(keyword.split()) == 1 and len(keyword) >= SINGLE_TOKEN_BRANDLIKE_MIN_LENGTH:
        flags.append("single_token_brandlike")
    return sorted(set(flags))


def cleanup_risk_score(flags: list[str]) -> int:
    score = 0
    for flag in flags:
        if flag in {"answer_key", "episode_noise", "date_noise"}:
            score += 25
        elif flag == "single_token_brandlike":
            score += 8
        else:
            score += 10
    return min(score, 60)


def clean_opportunity(opportunity: Opportunity) -> Opportunity | None:
    keyword = normalize_text(opportunity.keyword)
    if not keyword:
        return None
    if matches_any_keyword(keyword, COMPILED_BLACKLIST):
        return None
    if is_low_value_keyword(keyword):
        return None

    opportunity.keyword = keyword
    opportunity.source_query = (
        normalize_text(opportunity.source_query) if opportunity.source_query else ""
    )
    opportunity.source_queries = [
        normalize_text(item)
        for item in (
            opportunity.source_queries
            or ([] if not opportunity.source_query else [opportunity.source_query])
        )
        if item
    ]
    opportunity.source_queries = list(dict.fromkeys(opportunity.source_queries))
    if not opportunity.source_query and opportunity.source_queries:
        opportunity.source_query = opportunity.source_queries[0]

    flags = detect_cleanup_flags(keyword)
    if not flags:
        opportunity.cleanup_flags = []
        opportunity.cleanup_risk_score = 0
        return opportunity

    score = cleanup_risk_score(flags)
    opportunity.cleanup_flags = flags
    opportunity.cleanup_risk_score = score
    opportunity.opportunity_score = max(opportunity.opportunity_score - score, 0)
    if score >= 25:
        risk_note = f"命中清洗规则：{', '.join(flags)}。"
        opportunity.risk = f"{risk_note}{opportunity.risk}" if opportunity.risk else risk_note
        opportunity.priority = priority_from_score(opportunity.opportunity_score)
    return opportunity


def apply_data_cleaning(opportunities: list[Opportunity]) -> list[Opportunity]:
    cleaned: list[Opportunity] = []
    seen: set[str] = set()

    for opportunity in opportunities:
        cleaned_opportunity = clean_opportunity(opportunity)
        if cleaned_opportunity is None:
            continue
        if cleaned_opportunity.keyword in seen:
            continue
        seen.add(cleaned_opportunity.keyword)
        cleaned.append(cleaned_opportunity)

    return cleaned
