"""Markdown decision report and SEO metrics template export."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from trendtide.core.filter_v1 import Opportunity
from trendtide.core.seo_metrics import KeywordSeoMetrics
from trendtide.core.seo_metrics_csv import write_seo_metrics_template
from trendtide.output.artifacts import build_report_prefix


def _escape_cell(value: object) -> str:
    if isinstance(value, list):
        value = ", ".join(str(item) for item in value)
    text = str(value or "").replace("\n", "<br>")
    return text.replace("|", "\\|")


def _format_number(value: float | int | None, *, decimals: int = 3) -> str:
    if value is None:
        return "待补"
    if isinstance(value, int):
        return f"{value:,}"
    return f"{value:,.{decimals}f}"


def _format_percent(value: float | None) -> str:
    return "待补" if value is None else f"{value:,.1f}%"


def _metric_for(opportunity: Opportunity) -> KeywordSeoMetrics:
    return opportunity.seo_metrics or KeywordSeoMetrics(keyword=opportunity.keyword)


def _summary_table(opportunities: list[Opportunity]) -> list[str]:
    lines = [
        "| # | Keyword | SEO 决策 | Trend Score | GEO | KGR | EKGR | KDROI |",
        "|---:|---|---|---:|---|---:|---:|---:|",
    ]
    for index, opportunity in enumerate(opportunities, start=1):
        metric = _metric_for(opportunity)
        keyword_link = f"[{_escape_cell(opportunity.keyword)}]({opportunity.trends_url})"
        lines.append(
            "| "
            + " | ".join(
                [
                    str(index),
                    keyword_link,
                    metric.decision,
                    str(opportunity.opportunity_score),
                    _escape_cell(opportunity.main_countries),
                    _format_number(metric.kgr),
                    _format_number(metric.ekgr),
                    _format_percent(metric.kdroi),
                ]
            )
            + " |"
        )
    return lines


def _seo_detail(metric: KeywordSeoMetrics) -> list[str]:
    if not metric.is_complete:
        return [
            "- **状态：** 待补",
            f"- **缺失字段：** `{', '.join(metric.missing_fields)}`",
            "- **说明：** 未使用零值或推测值代替缺失数据；填写 CSV 后重新运行。",
        ]

    cost = metric.estimated_backlink_cost_usd
    referring_domains = metric.estimated_referring_domains
    cost_source = "人工覆盖" if metric.backlink_cost_usd is not None else "KD→RD 阶梯估算"
    return [
        f"- **Inputs：** intitle `{metric.intitle_count:,}`；月搜索量 `{metric.monthly_volume:,}`；KD `{metric.kd:g}`；点击价值 `${metric.click_value_usd:g}`",
        f"- **KGR：** `{_format_number(metric.kgr)}` — intitle / monthly volume",
        f"- **EKGR：** `{_format_number(metric.ekgr)}` — intitle × (1 + KD/100) / volume",
        f"- **KDROI：** `{_format_percent(metric.kdroi)}` — ((年点击价值 / 外链成本) - 1) × 100%",
        f"- **外链估算：** `${cost:,.0f}` / 约 `{referring_domains}` 条 referring domains（{cost_source}）",
        f"- **结论：** {metric.verdict()}",
    ]


def _opportunity_detail(index: int, opportunity: Opportunity) -> list[str]:
    metric = _metric_for(opportunity)
    source_queries = opportunity.source_queries or (
        [opportunity.source_query] if opportunity.source_query else []
    )
    risk = opportunity.risk or "未命中已配置的清洗/热点风险；仍需人工核验 SERP 与公式。"

    lines = [
        f"## {index}. {opportunity.keyword}",
        "",
        f"**SEO 决策：{metric.decision}** · Trend Score `{opportunity.opportunity_score}` · Rising `{opportunity.heat_growth}` · GEO `{', '.join(opportunity.main_countries) or 'N/A'}`",
        "",
        "### 趋势证据",
        "",
        f"- **来源词：** {', '.join(source_queries) or 'N/A'}",
        f"- **区域：** {opportunity.trend_region or ','.join(opportunity.main_countries) or 'N/A'}",
        f"- **风险：** {risk}",
        "",
        "### SEO Mini Tool",
        "",
        *_seo_detail(metric),
        "",
        "### 建站交付",
        "",
        f"- **Slug：** `{opportunity.suggested_slug}`",
        f"- **SEO Title：** {opportunity.seo_title}",
        f"- **H1：** {opportunity.seo_h1}",
        f"- **Core Logic / Formula：** {opportunity.core_logic}",
        f"- **复核链接：** [domain]({opportunity.domain_check_url}) · [trends]({opportunity.trends_url})",
        "",
    ]
    return lines


def export_opportunities(
    opportunities: list[Opportunity],
    *,
    trend_geos: list[str],
    seo_candidate_pool: list[Opportunity] | None = None,
    imported_metrics: dict[str, KeywordSeoMetrics] | None = None,
) -> list[Path]:
    created_at = datetime.now()
    prefix = build_report_prefix(created_at)
    report_path = prefix.with_suffix(".md")
    metrics_path = prefix.with_name(f"{prefix.name}_seo_metrics.csv")
    candidates = seo_candidate_pool or opportunities
    write_seo_metrics_template(
        metrics_path,
        [item.keyword for item in candidates],
        imported_metrics,
    )

    metrics_status = (
        "已导入人工 SEO 数据并按结论重排"
        if imported_metrics is not None
        else "尚未导入 SEO 数据；当前保持趋势排序"
    )
    lines = [
        "# TrendTide V4 关键词机会报告",
        "",
        f"- **Generated：** {created_at.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Scope：** Google Autocomplete → Google Trends ({'/'.join(trend_geos)}) → 规则筛选 → SEO Mini Tool → 建站交付",
        f"- **SEO Metrics：** {metrics_status}",
        f"- **Metrics CSV：** `{metrics_path.as_posix()}`",
        "",
        "> KGR = intitle / 月搜索量；EKGR = intitle × (1 + KD/100) / 月搜索量。低于 0.25 通常更清晰。",
        "> KDROI = ((月搜索量 / 30 × 点击价值 × 365) / 预估外链成本 - 1) × 100%。大于 100% 优先，0–100% 复核，低于 0 谨慎。",
        "> 默认点击价值为 $0.1；KD→RD 与外链成本均为粗估，不是 Ahrefs 官方 API 数据或收益保证。",
        "",
        "## Top 5 摘要",
        "",
        *_summary_table(opportunities),
        "",
    ]

    if imported_metrics is None:
        lines.extend(
            [
                "### 下一步",
                "",
                "1. 在 Metrics CSV 中填写 `intitle_count`、`monthly_volume`、`kd`。",
                "2. `backlink_cost_usd` 可留空使用 KD→RD 估算；`click_value_usd` 默认 0.1。",
                f'3. 重新运行：`uv run trendtide --seo-metrics "{metrics_path.as_posix()}"`。',
                "",
            ]
        )

    for index, opportunity in enumerate(opportunities, start=1):
        lines.extend(_opportunity_detail(index, opportunity))

    report_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return [report_path, metrics_path]
