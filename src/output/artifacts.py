"""Shared artifact path helpers for TrendTide."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


REPORTS_ROOT = Path("reports")
REPORT_PREFIX = "trendtide_v3_opportunities"
ANALYSIS_MD_NAME = "analysis_report.md"
ANALYSIS_JSON_NAME = "analysis_report.json"
RAW_DIR_NAME = "raw"
AI_DIR_NAME = "ai"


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


def build_report_raw_dir(created_at: datetime | None = None) -> Path:
    current = created_at or datetime.now()
    output_dir = build_report_run_dir(current) / RAW_DIR_NAME
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def build_report_ai_dir(created_at: datetime | None = None) -> Path:
    current = created_at or datetime.now()
    output_dir = build_report_run_dir(current) / AI_DIR_NAME
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def build_report_prefix(created_at: datetime | None = None, output_dir: Path | None = None) -> Path:
    current = created_at or datetime.now()
    target_dir = output_dir or build_report_raw_dir(current)
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir / f"{current.strftime('%H-%M-%S')}_{REPORT_PREFIX}"


def resolve_analysis_output_dir(report_path: Path, output_dir: Path | None = None) -> Path:
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir

    parent = report_path.parent
    if parent.name.lower() == RAW_DIR_NAME:
        target_dir = parent.parent / AI_DIR_NAME
    else:
        target_dir = parent
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir


def latest_report_path(directory: Path) -> Path | None:
    candidates = sorted(directory.rglob(f"*_{REPORT_PREFIX}.csv"))
    if candidates:
        return candidates[-1]
    candidates = sorted(directory.rglob(f"*_{REPORT_PREFIX}.xlsx"))
    if candidates:
        return candidates[-1]
    return None
