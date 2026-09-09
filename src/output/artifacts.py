"""Shared artifact path helpers for TrendTide."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

REPORTS_ROOT = Path("reports")
REPORT_PREFIX = "trendtide_v4_top_tools"


def build_report_dir(created_at: datetime | None = None) -> Path:
    current = created_at or datetime.now()
    output_dir = REPORTS_ROOT / current.strftime("%Y-%m-%d")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def build_report_run_dir(created_at: datetime | None = None) -> Path:
    current = created_at or datetime.now()
    output_dir = build_report_dir(current) / current.strftime("%H-%M-%S")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def build_report_prefix(created_at: datetime | None = None, output_dir: Path | None = None) -> Path:
    current = created_at or datetime.now()
    target_dir = output_dir or build_report_run_dir(current)
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir / f"{current.strftime('%H-%M-%S')}_{REPORT_PREFIX}"


def latest_report_path(directory: Path) -> Path | None:
    candidates = sorted(directory.rglob(f"*_{REPORT_PREFIX}.md"))
    if candidates:
        return candidates[-1]
    return None
