"""CLI for second-stage TrendTide report analysis."""

from __future__ import annotations

import argparse
from pathlib import Path

from config.settings import POST_ANALYSIS_METRICS_PATH, build_ai_client
from report_analyzer import analyze_report_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze a TrendTide report CSV/XLSX.")
    parser.add_argument("report", help="Path to report CSV/XLSX or a directory containing one")
    parser.add_argument("--metrics", default="", help="Optional SEO metrics CSV with keyword,intitle_count,monthly_volume,kd,backlink_cost_usd,click_value_usd")
    parser.add_argument("--output-dir", default="", help="Optional output directory")
    return parser.parse_args()


def resolve_report_path(raw: str) -> Path:
    path = Path(raw)
    if path.is_file():
        return path
    if path.is_dir():
        candidates = sorted(path.glob("*_trendtide_v3_opportunities.csv"))
        if candidates:
            return candidates[-1]
        candidates = sorted(path.glob("*_trendtide_v3_opportunities.xlsx"))
        if candidates:
            return candidates[-1]
    raise FileNotFoundError(f"找不到可分析的报告: {raw}")


def main() -> None:
    args = parse_args()
    report_path = resolve_report_path(args.report)
    metrics_path = Path(args.metrics) if args.metrics else (Path(POST_ANALYSIS_METRICS_PATH) if POST_ANALYSIS_METRICS_PATH else None)
    output_dir = Path(args.output_dir) if args.output_dir else None
    client = build_ai_client()
    md_path, json_path = analyze_report_file(report_path, client=client, metrics_path=metrics_path, output_dir=output_dir)
    print(md_path)
    print(json_path)


if __name__ == "__main__":
    main()
