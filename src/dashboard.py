"""Static dashboard generator."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from filter_v1 import Opportunity


def render_badge(value: str) -> str:
    return f"<span class='badge'>{escape(value)}</span>" if value else ""


def export_dashboard(output_dir: Path, opportunities: list[Opportunity]) -> Path:
    dashboard_path = output_dir / "dashboard.html"
    rows = []
    for item in opportunities:
        rows.append(
            f"""
            <tr>
              <td><strong>{escape(item.keyword)}</strong><div>{escape(item.v2_summary)}</div></td>
              <td>{item.v2_score}</td>
              <td>{render_badge(item.priority)} {render_badge(item.search_intent)}</td>
              <td>{escape(item.demand_explanation)}</td>
              <td>{escape(item.risk)}</td>
              <td><a href="{escape(item.trends_url)}">Trends</a> · <a href="{escape(item.domain_check_url)}">Domain</a></td>
              <td>{escape(item.status)}<div>{escape(item.assignee)}</div></td>
            </tr>
            """
        )

    payload = json.dumps([item.to_dict() for item in opportunities], ensure_ascii=False)
    dashboard_path.write_text(
        f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>TrendTide V3 Dashboard</title>
  <style>
    body {{ margin: 0; font-family: Arial, "Microsoft YaHei", sans-serif; color: #18222d; background: #f6f8fa; }}
    header {{ padding: 24px 32px; background: #12343b; color: white; }}
    main {{ padding: 24px 32px; }}
    table {{ width: 100%; border-collapse: collapse; background: white; }}
    th, td {{ border-bottom: 1px solid #e3e8ef; padding: 12px; text-align: left; vertical-align: top; }}
    th {{ background: #eef3f6; font-size: 13px; }}
    .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; background: #d8ecff; margin-right: 4px; font-size: 12px; }}
    textarea {{ width: 100%; min-height: 180px; margin-top: 20px; }}
  </style>
</head>
<body>
  <header>
    <h1>观潮 TrendTide 机会工作台</h1>
    <div>本地静态看板：筛选、复核、分配和状态管理的起点。</div>
  </header>
  <main>
    <table>
      <thead>
        <tr><th>关键词</th><th>分数</th><th>类型</th><th>需求</th><th>风险</th><th>链接</th><th>状态</th></tr>
      </thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
    <textarea readonly>{escape(payload)}</textarea>
  </main>
</body>
</html>
""",
        encoding="utf-8",
    )
    return dashboard_path
