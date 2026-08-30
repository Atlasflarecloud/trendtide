"""Second-stage analysis for generated CSV/XLSX opportunity reports."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

from config.settings import POST_ANALYSIS_TOP_N
from core.seo_metrics import KeywordSeoMetrics
from output.artifacts import ANALYSIS_JSON_NAME, ANALYSIS_MD_NAME, resolve_analysis_output_dir

PRIORITY_ORDER = {"高": 0, "中": 1, "低": 2}


@dataclass(slots=True)
class AnalysisOutput:
    summary: str
    top_opportunities: list[dict]
    skip_notes: list[dict]
    cluster_notes: list[dict]
    seo_notes: list[dict]
    next_actions: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def read_csv_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def read_xlsx_rows(path: Path) -> list[dict]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise RuntimeError("未安装 openpyxl，无法读取 xlsx。") from exc

    workbook = load_workbook(path, read_only=True, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(item or "").strip() for item in rows[0]]
    records: list[dict] = []
    for row in rows[1:]:
        records.append({headers[index]: row[index] for index in range(min(len(headers), len(row)))})
    return records


def load_rows(report_path: Path) -> list[dict]:
    if report_path.suffix.lower() == ".csv":
        return read_csv_rows(report_path)
    if report_path.suffix.lower() == ".xlsx":
        return read_xlsx_rows(report_path)
    raise ValueError(f"Unsupported report file: {report_path}")


def _parse_int(value) -> int | None:
    try:
        if value in ("", None):
            return None
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _parse_float(value) -> float | None:
    try:
        if value in ("", None):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def normalize_row(row: dict) -> dict:
    normalized = dict(row)
    for field in ["机会分", "社区信号分", "Sitemap信号分", "热点风险分", "出现次数"]:
        normalized[field] = _parse_int(normalized.get(field)) or 0
    return normalized


def load_metrics(metrics_path: Path | None) -> dict[str, KeywordSeoMetrics]:
    if not metrics_path or not metrics_path.exists():
        return {}

    metrics: dict[str, KeywordSeoMetrics] = {}
    with metrics_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            keyword = str(row.get("keyword", "")).strip().lower()
            if not keyword:
                continue
            metrics[keyword] = KeywordSeoMetrics(
                keyword=keyword,
                intitle_count=_parse_int(row.get("intitle_count")),
                monthly_volume=_parse_int(row.get("monthly_volume")),
                kd=_parse_float(row.get("kd")),
                backlink_cost_usd=_parse_float(row.get("backlink_cost_usd")),
                click_value_usd=_parse_float(row.get("click_value_usd")) or 0.1,
            )
    return metrics


def score_row(row: dict) -> int:
    score = int(row.get("机会分") or 0)
    if row.get("状态") == "已建站":
        score += 10
    score -= int(row.get("热点风险分") or 0)
    return score


def get_row_value(row: dict, *names: str, default: str = "") -> str:
    for name in names:
        value = row.get(name)
        if value not in (None, ""):
            return str(value)
    return default


def row_to_opportunity_item(row: dict) -> dict:
    keyword = get_row_value(row, "keyword", "关键词")
    reason = get_row_value(
        row,
        "reason",
        "demand_explanation",
        "需求解释",
        default="优先复核该机会。",
    )
    page_type = get_row_value(
        row,
        "page_type",
        "landing_suggestion",
        "落地建议",
        default="站点 / 工具 / 内容",
    )
    urgency = get_row_value(row, "urgency", "priority", "优先级", default="中")
    risk = get_row_value(row, "risk", "风险", default="需要人工复核")
    return {
        "keyword": keyword,
        "reason": reason,
        "page_type": page_type,
        "urgency": urgency,
        "risk": risk,
    }


def sort_rows(rows: list[dict]) -> list[dict]:
    return sorted(
        rows,
        key=lambda row: (
            PRIORITY_ORDER.get(str(row.get("优先级", "中")).strip(), 1),
            -score_row(row),
        ),
    )


def cluster_rows(rows: list[dict]) -> list[dict]:
    buckets: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        intent = str(row.get("搜索意图") or "未知").strip()
        keyword = str(row.get("关键词") or row.get("keyword") or "").strip()
        buckets[intent].append(keyword)
    return [
        {"cluster": cluster, "count": len(keywords), "keywords": keywords[:10]}
        for cluster, keywords in sorted(
            buckets.items(), key=lambda item: len(item[1]), reverse=True
        )
    ]


def local_summary(rows: list[dict], metrics: dict[str, KeywordSeoMetrics]) -> AnalysisOutput:
    sorted_rows = sort_rows(rows)
    top_rows = sorted_rows[:POST_ANALYSIS_TOP_N]
    skip_notes = [
        {
            "keyword": get_row_value(row, "keyword", "关键词"),
            "reason": "排在后面或分数较低，先不投入。",
        }
        for row in sorted_rows[POST_ANALYSIS_TOP_N : POST_ANALYSIS_TOP_N + 10]
    ]
    seo_notes = []
    for row in top_rows:
        metric = metrics.get(get_row_value(row, "keyword", "关键词").lower())
        if not metric:
            continue
        seo_notes.append(
            {
                "keyword": get_row_value(row, "keyword", "关键词"),
                "kgr": metric.kgr,
                "ekgr": metric.ekgr,
                "kdroi": metric.kdroi,
                "verdict": metric.verdict(),
            }
        )

    return AnalysisOutput(
        summary=f"本次共有 {len(rows)} 条机会，优先建议先看前 {len(top_rows)} 条。",
        top_opportunities=[row_to_opportunity_item(row) for row in top_rows[:20]],
        skip_notes=skip_notes,
        cluster_notes=cluster_rows(rows),
        seo_notes=seo_notes[:20],
        next_actions=[
            "先处理高优先级且搜索意图明确的词。",
            "对短期热点和考试/影视/新闻词直接降权。",
            "如果有 intitle / volume / KD，补算 KGR / EKGR / KDROI 再决定是否做 SEO 页。",
        ],
    )


def build_ai_prompt(rows: list[dict], metrics: dict[str, KeywordSeoMetrics]) -> str:
    payload = {
        "records": rows[:POST_ANALYSIS_TOP_N],
        "seo_metrics": [
            {
                "keyword": metric.keyword,
                "intitle_count": metric.intitle_count,
                "monthly_volume": metric.monthly_volume,
                "kd": metric.kd,
                "kgr": metric.kgr,
                "ekgr": metric.ekgr,
                "kdroi": metric.kdroi,
                "verdict": metric.verdict(),
            }
            for metric in list(metrics.values())[:POST_ANALYSIS_TOP_N]
        ],
    }
    return f"""
你是 TrendTide 的二次分析员。下面是一批已经爬取并初筛后的关键词机会，请只基于这些结构化数据做二次判断。

目标：
1. 去掉明显不值得做的词
2. 把关键词分成几个可执行簇
3. 找出最值得先做的 10-20 个机会
4. 如果给了 SEO 指标，请结合 KGR / EKGR / KDROI 做判断
5. 输出尽量保守，不要夸大流量或收益

请输出 JSON，结构必须包含：
- summary: 总结
- top_opportunities: [{{keyword, reason, page_type, urgency, risk}}]
- skip_notes: [{{keyword, reason}}]
- cluster_notes: [{{cluster, count, keywords}}]
- seo_notes: [{{keyword, kgr, ekgr, kdroi, verdict}}]
- next_actions: [步骤列表]

数据：
{json.dumps(payload, ensure_ascii=False, indent=2)}
"""


def parse_ai_json(content: str) -> dict:
    text = content.strip()
    if text.startswith("```json"):
        text = text.removeprefix("```json").strip()
    if text.endswith("```"):
        text = text.removesuffix("```").strip()
    return json.loads(text)


def analyze_report_with_ai(
    client, rows: list[dict], metrics: dict[str, KeywordSeoMetrics]
) -> AnalysisOutput:
    if client is None or not getattr(client, "api_key", None):
        return local_summary(rows, metrics)

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": build_ai_prompt(rows, metrics)}],
            temperature=0.2,
        )
        parsed = parse_ai_json(response.choices[0].message.content or "{}")
    except Exception:
        return local_summary(rows, metrics)

    return AnalysisOutput(
        summary=str(parsed.get("summary", "")),
        top_opportunities=list(parsed.get("top_opportunities", [])),
        skip_notes=list(parsed.get("skip_notes", [])),
        cluster_notes=list(parsed.get("cluster_notes", [])),
        seo_notes=list(parsed.get("seo_notes", [])),
        next_actions=[str(item) for item in parsed.get("next_actions", [])],
    )


def render_markdown(
    output: AnalysisOutput,
    source_name: str,
    rows: list[dict],
    metrics: dict[str, KeywordSeoMetrics],
) -> str:
    lines = [
        "# TrendTide 二次分析报告",
        "",
        f"- 来源：`{source_name}`",
        f"- 总行数：{len(rows)}",
        f"- 分析时间：{datetime.now().isoformat(timespec='seconds')}",
        "",
        "## 总结",
        output.summary or "无摘要",
        "",
        "## Top 机会",
    ]

    if output.top_opportunities:
        lines.append("| 关键词 | 理由 | 页面类型 | 紧急度 | 风险 |")
        lines.append("|---|---|---|---|---|")
        for item in output.top_opportunities[:20]:
            lines.append(
                f"| {item.get('keyword', item.get('关键词', ''))} | {item.get('reason', item.get('需求解释', ''))} | {item.get('page_type', item.get('落地建议', ''))} | {item.get('urgency', item.get('优先级', ''))} | {item.get('risk', item.get('风险', ''))} |"
            )
    else:
        lines.append("无")

    lines.extend(["", "## 可跳过"])
    if output.skip_notes:
        for item in output.skip_notes[:20]:
            lines.append(f"- {item.get('keyword', '')}: {item.get('reason', '')}")
    else:
        lines.append("无")

    lines.extend(["", "## 分簇"])
    if output.cluster_notes:
        for item in output.cluster_notes[:20]:
            lines.append(f"- {item.get('cluster', '')}: {item.get('count', 0)} 条")
    else:
        lines.append("无")

    if metrics:
        lines.extend(["", "## SEO 指标"])
        if output.seo_notes:
            lines.append("| 关键词 | KGR | EKGR | KDROI | 结论 |")
            lines.append("|---|---|---|---|---|")
            for item in output.seo_notes[:20]:
                lines.append(
                    f"| {item.get('keyword', '')} | {item.get('kgr', '')} | {item.get('ekgr', '')} | {item.get('kdroi', '')} | {item.get('verdict', '')} |"
                )
        else:
            lines.append("未提供可计算的 SEO 指标。")

    lines.extend(["", "## 下一步动作"])
    if output.next_actions:
        for action in output.next_actions:
            lines.append(f"- {action}")
    else:
        lines.append("- 先挑前 10 个高分词人工复核 SERP。")

    return "\n".join(lines) + "\n"


def analyze_report_file(
    report_path: Path, client=None, metrics_path: Path | None = None, output_dir: Path | None = None
) -> tuple[Path, Path]:
    rows = [normalize_row(row) for row in load_rows(report_path)]
    rows = sort_rows(rows)
    metrics = load_metrics(metrics_path)
    output = analyze_report_with_ai(client, rows, metrics)

    target_dir = resolve_analysis_output_dir(report_path, output_dir)
    md_path = target_dir / ANALYSIS_MD_NAME
    json_path = target_dir / ANALYSIS_JSON_NAME

    md_path.write_text(render_markdown(output, report_path.name, rows, metrics), encoding="utf-8")
    json_path.write_text(
        json.dumps(output.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return md_path, json_path
