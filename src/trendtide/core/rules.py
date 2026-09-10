"""Keyword quality rules for TrendTide."""

from __future__ import annotations

from trendtide.config.settings import BLACKLIST_KEYWORDS, HOTSPOT_KEYWORDS
from trendtide.core.filter_v1 import Opportunity, priority_from_score
from trendtide.core.keyword_matching import compile_keyword_patterns, find_keyword_matches

BLACKLIST_PATTERNS = compile_keyword_patterns(BLACKLIST_KEYWORDS)
HOTSPOT_PATTERNS = compile_keyword_patterns(HOTSPOT_KEYWORDS)


def apply_quality_rules(opportunities: list[Opportunity]) -> list[Opportunity]:
    filtered: list[Opportunity] = []

    for opportunity in opportunities:
        black_hits = find_keyword_matches(opportunity.keyword, BLACKLIST_PATTERNS)
        if black_hits:
            continue

        hotspot_hits = find_keyword_matches(opportunity.keyword, HOTSPOT_PATTERNS)
        if hotspot_hits:
            opportunity.hotspot_flags = hotspot_hits
            opportunity.hotspot_risk_score = min(10 + len(hotspot_hits) * 10, 40)
            opportunity.opportunity_score = max(
                opportunity.opportunity_score - opportunity.hotspot_risk_score, 0
            )
            opportunity.priority = priority_from_score(opportunity.opportunity_score)
            risk_note = f"命中短期热点规则：{', '.join(hotspot_hits)}。"
            opportunity.risk = f"{risk_note}{opportunity.risk}" if opportunity.risk else risk_note

        filtered.append(opportunity)

    return filtered
