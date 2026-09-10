"""Single-file Markdown export for TrendTide V4."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from trendtide.core.filter_v1 import Opportunity
from trendtide.output.artifacts import build_report_prefix


def _escape_cell(value: object) -> str:
    if isinstance(value, list):
        value = ", ".join(str(item) for item in value)
    text = str(value or "").replace("\n", "<br>")
    return text.replace("|", "\\|")


def _keyword_link(opportunity: Opportunity) -> str:
    return f"[{_escape_cell(opportunity.keyword)}]({opportunity.trends_url})"


def export_opportunities(opportunities: list[Opportunity], *, trend_geos: list[str]) -> list[Path]:
    created_at = datetime.now()
    path = build_report_prefix(created_at).with_suffix(".md")

    lines = [
        "# TrendTide V4 Top Tool Keywords",
        "",
        f"- Generated: {created_at.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- Scope: Google Autocomplete -> Google Trends ({'/'.join(trend_geos)}) -> rule filter -> LLM delivery pack",
        "",
        "| # | Keyword | Score | GEO | Slug | SEO Title | H1 | Core Logic / Formula | Links |",
        "|---:|---|---:|---|---|---|---|---|---|",
    ]

    for index, opportunity in enumerate(opportunities, start=1):
        domain_link = f"[domain]({opportunity.domain_check_url})"
        trends_link = f"[trends]({opportunity.trends_url})"
        lines.append(
            "| "
            + " | ".join(
                [
                    str(index),
                    _keyword_link(opportunity),
                    str(opportunity.opportunity_score),
                    _escape_cell(opportunity.main_countries),
                    _escape_cell(opportunity.suggested_slug),
                    _escape_cell(opportunity.seo_title),
                    _escape_cell(opportunity.seo_h1),
                    _escape_cell(opportunity.core_logic),
                    f"{domain_link} / {trends_link}",
                ]
            )
            + " |"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [path]
