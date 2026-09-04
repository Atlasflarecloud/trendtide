"""Export CHAOXUN-V1 opportunity lists."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from html import escape
from pathlib import Path

from core.filter_v1 import Opportunity
from output.artifacts import build_report_prefix, build_report_raw_dir

FIELDS = [
    ("keyword", "关键词"),
    ("heat_growth", "热度涨幅"),
    ("main_countries", "主要国家"),
    ("is_new_word", "新词判定"),
    ("source_query", "来源词根"),
    ("source_queries", "来源词根合集"),
    ("opportunity_score", "机会分"),
    ("search_intent", "搜索意图"),
    ("demand_explanation", "需求解释"),
    ("risk", "风险"),
    ("landing_suggestion", "落地建议"),
    ("validation_action", "今日验证动作"),
    ("monetization", "变现方式"),
    ("domain_check_url", "域名检查"),
    ("trends_url", "趋势复核"),
    ("community_signal_score", "社区信号分"),
    ("community_evidence", "社区证据"),
    ("sitemap_signal_score", "Sitemap信号分"),
    ("sitemap_evidence", "Sitemap证据"),
    ("first_seen_at", "首次发现"),
    ("last_seen_at", "最近出现"),
    ("seen_count", "出现次数"),
    ("status", "状态"),
    ("notes", "备注"),
    ("hotspot_flags", "热点标签"),
    ("hotspot_risk_score", "热点风险分"),
    ("cleanup_flags", "清洗标签"),
    ("cleanup_risk_score", "清洗风险分"),
    ("priority", "优先级"),
    ("trend_region", "趋势区域"),
]


def serialize_value(value) -> str:
    if isinstance(value, list):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    if value is None:
        return ""
    return str(value)


def build_rows(opportunities: list[Opportunity]) -> list[dict]:
    return [
        {field: serialize_value(getattr(item, field)) for field, _ in FIELDS}
        for item in opportunities
    ]


def export_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=[field for field, _ in FIELDS])
        writer.writerow({field: label for field, label in FIELDS})
        writer.writerows(rows)


def export_json(path: Path, opportunities: list[Opportunity]) -> None:
    path.write_text(
        json.dumps([item.to_dict() for item in opportunities], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def export_html(path: Path, rows: list[dict]) -> None:
    headers = "".join(f"<th>{escape(label)}</th>" for _, label in FIELDS)
    body = "\n".join(
        "<tr>" + "".join(f"<td>{escape(row[field])}</td>" for field, _ in FIELDS) + "</tr>"
        for row in rows
    )
    path.write_text(
        f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>观潮需求雷达 V3</title>
  <style>
    body {{ font-family: Arial, "Microsoft YaHei", sans-serif; margin: 32px; color: #172026; }}
    h1 {{ font-size: 24px; margin-bottom: 16px; }}
    table {{ border-collapse: collapse; width: 100%; font-size: 14px; }}
    th, td {{ border: 1px solid #d8dee4; padding: 10px; vertical-align: top; }}
    th {{ background: #f4f7f9; text-align: left; }}
    tr:nth-child(even) {{ background: #fbfcfd; }}
  </style>
</head>
<body>
  <h1>观潮 TrendTide 机会工作台 / CHAOXUN-V3</h1>
  <table>
    <thead><tr>{headers}</tr></thead>
    <tbody>{body}</tbody>
  </table>
</body>
</html>
""",
        encoding="utf-8",
    )


def export_xlsx(path: Path, rows: list[dict]) -> None:
    try:
        from openpyxl import Workbook
    except ImportError:
        print("未安装 openpyxl，跳过 xlsx 导出。")
        return

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "机会清单"
    sheet.append([label for _, label in FIELDS])
    for row in rows:
        sheet.append([row[field] for field, _ in FIELDS])

    for column_cells in sheet.columns:
        max_length = max(len(str(cell.value or "")) for cell in column_cells)
        sheet.column_dimensions[column_cells[0].column_letter].width = min(max_length + 2, 48)

    workbook.save(path)


def export_opportunities(opportunities: list[Opportunity]) -> list[Path]:
    created_at = datetime.now()
    raw_dir = build_report_raw_dir(created_at)
    prefix = build_report_prefix(created_at, output_dir=raw_dir)

    rows = build_rows(opportunities)
    csv_path = prefix.with_suffix(".csv")
    json_path = prefix.with_suffix(".json")
    html_path = prefix.with_suffix(".html")
    xlsx_path = prefix.with_suffix(".xlsx")

    export_csv(csv_path, rows)
    export_json(json_path, opportunities)
    export_html(html_path, rows)
    export_xlsx(xlsx_path, rows)

    return [path for path in [xlsx_path, csv_path, json_path, html_path] if path.exists()]
