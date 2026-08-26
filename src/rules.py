"""Keyword quality rules for TrendTide."""

from __future__ import annotations

from config.settings import BLACKLIST_KEYWORDS, HOTSPOT_KEYWORDS
from filter_v1 import Opportunity, priority_from_score


def contains_any(keyword: str, terms: list[str]) -> list[str]:
    lowered = keyword.lower()
    return [term for term in terms if term.lower() in lowered]


def apply_quality_rules(opportunities: list[Opportunity]) -> list[Opportunity]:
    filtered: list[Opportunity] = []

    for opportunity in opportunities:
        black_hits = contains_any(opportunity.keyword, BLACKLIST_KEYWORDS)
        if black_hits:
            continue

        hotspot_hits = contains_any(opportunity.keyword, HOTSPOT_KEYWORDS)
        if hotspot_hits:
            opportunity.hotspot_flags = hotspot_hits
            opportunity.hotspot_risk_score = min(10 + len(hotspot_hits) * 10, 40)
            opportunity.opportunity_score = max(opportunity.opportunity_score - opportunity.hotspot_risk_score, 0)
            opportunity.v2_score = max((opportunity.v2_score or opportunity.opportunity_score) - opportunity.hotspot_risk_score, 0)
            opportunity.priority = priority_from_score(opportunity.v2_score or opportunity.opportunity_score)
            risk_note = f"命中短期热点规则：{', '.join(hotspot_hits)}。"
            opportunity.risk = f"{risk_note}{opportunity.risk}" if opportunity.risk else risk_note

        filtered.append(opportunity)

    return filtered
