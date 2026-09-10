"""CLI entrypoint for TrendTide region-based runs."""

from __future__ import annotations

import argparse

from trendtide.config.settings import TREND_REGION_PRESETS
from trendtide.orchestration.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run TrendTide with a chosen geo region.")
    parser.add_argument(
        "--region",
        default="core",
        choices=sorted(TREND_REGION_PRESETS.keys()),
        help="Geo region preset",
    )
    parser.add_argument(
        "--geos",
        default="",
        help="Optional custom geo list, comma-separated, overrides --region",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    trend_geos = [item.strip().upper() for item in args.geos.split(",") if item.strip()]
    trend_region = args.region
    if trend_geos:
        trend_region = "custom"
    else:
        trend_geos = TREND_REGION_PRESETS[trend_region]
    print(f"当前趋势区域: {trend_region}")
    print(f"本次 GEO: {', '.join(trend_geos)}")
    run_pipeline(trend_geos=trend_geos, trend_region=trend_region)


if __name__ == "__main__":
    main()
