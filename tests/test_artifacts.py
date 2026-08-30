"""Artifact path tests."""

# ruff: noqa: I001

from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from output.artifacts import (
    AI_DIR_NAME,
    RAW_DIR_NAME,
    build_report_ai_dir,
    build_report_dir,
    build_report_prefix,
    build_report_raw_dir,
    latest_report_path,
    resolve_analysis_output_dir,
)


class ArtifactPathTests(unittest.TestCase):
    def test_builds_nested_report_dirs(self) -> None:
        created_at = datetime(2026, 8, 29, 10, 14, 6)

        day_dir = build_report_dir(created_at)
        run_dir = day_dir / "10-14-06"
        raw_dir = build_report_raw_dir(created_at)
        ai_dir = build_report_ai_dir(created_at)
        prefix = build_report_prefix(created_at, output_dir=raw_dir)

        self.assertEqual(day_dir, Path("reports/2026-08-29"))
        self.assertEqual(raw_dir, Path("reports/2026-08-29/10-14-06") / RAW_DIR_NAME)
        self.assertEqual(ai_dir, Path("reports/2026-08-29/10-14-06") / AI_DIR_NAME)
        self.assertEqual(prefix, raw_dir / "10-14-06_trendtide_v3_opportunities")
        self.assertTrue(run_dir.exists())

    def test_resolve_analysis_output_dir_prefers_ai_sibling(self) -> None:
        report_path = Path(
            "reports/2026-08-29/10-14-06/raw/10-14-06_trendtide_v3_opportunities.csv"
        )

        target_dir = resolve_analysis_output_dir(report_path)

        self.assertEqual(target_dir, Path("reports/2026-08-29/10-14-06/ai"))

    def test_latest_report_path_searches_recursively(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "2026-08-29" / "10-14-06" / "raw").mkdir(parents=True)
            (root / "2026-08-29" / "22-41-18" / "raw").mkdir(parents=True)
            older = (
                root / "2026-08-29" / "10-14-06" / "raw" / "10-14-06_trendtide_v3_opportunities.csv"
            )
            newer = (
                root / "2026-08-29" / "22-41-18" / "raw" / "22-41-18_trendtide_v3_opportunities.csv"
            )
            older.write_text("x", encoding="utf-8")
            newer.write_text("y", encoding="utf-8")

            self.assertEqual(latest_report_path(root), newer)


if __name__ == "__main__":
    unittest.main()
