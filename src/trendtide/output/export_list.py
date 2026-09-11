"""Markdown report export."""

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


def _trend_summary_table(opportunities: list[Opportunity]) -> list[str]:
    lines = [
        "| # | Keyword | Trend Score | Rising | GEO | 来源词 |",
        "|---:|---|---:|---:|---|---|",
    ]
    for index, opportunity in enumerate(opportunities, start=1):
        keyword_link = f"[{_escape_cell(opportunity.keyword)}]({opportunity.trends_url})"
        source_queries = opportunity.source_queries or (
            [opportunity.source_query] if opportunity.source_query else []
        )
        lines.append(
            "| "
            + " | ".join(
                [
                    str(index),
                    keyword_link,
                    str(opportunity.opportunity_score),
                    _escape_cell(opportunity.heat_growth),
                    _escape_cell(opportunity.main_countries),
                    _escape_cell(source_queries or "N/A"),
                ]
            )
            + " |"
        )
    return lines


def _opportunity_detail(
    index: int,
    opportunity: Opportunity,
) -> list[str]:
    source_queries = opportunity.source_queries or (
        [opportunity.source_query] if opportunity.source_query else []
    )
    risk = opportunity.risk or "未发现已配置风险；仍需人工核验 SERP 与公式。"

    lines = [
        f"## {index}. {opportunity.keyword}",
        "",
        f"**Trend Score `{opportunity.opportunity_score}` · Rising `{opportunity.heat_growth}` · GEO `{', '.join(opportunity.main_countries) or 'N/A'}`**",
        "",
        f"- **来源词：** {', '.join(source_queries) or 'N/A'}",
        f"- **风险：** {risk}",
    ]
    lines.extend(
        [
            "",
            "### 人工复核",
            "",
            "- 检查搜索结果页、真实搜索意图和现有竞争者。",
            "- 确认工具是否能用公开资料或简单规则可靠实现。",
            f"- **复核链接：** [domain]({opportunity.domain_check_url}) · [trends]({opportunity.trends_url})",
            "",
        ]
    )
    return lines


def export_opportunities(
    opportunities: list[Opportunity],
    *,
    trend_geos: list[str],
) -> list[Path]:
    created_at = datetime.now()
    prefix = build_report_prefix(created_at)
    report_path = prefix.with_suffix(".md")
    lines = [
        "# TrendTide V4 关键词机会报告",
        "",
        f"- **Generated：** {created_at.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Scope：** Google Autocomplete → Google Trends ({'/'.join(trend_geos)}) → 规则筛选 → 人工复核",
        "",
    ]
    lines.extend(["## 趋势候选（全部筛选结果）", "", *_trend_summary_table(opportunities), ""])

    for index, opportunity in enumerate(opportunities, start=1):
        lines.extend(
            _opportunity_detail(
                index,
                opportunity,
            )
        )

    report_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return [report_path]
