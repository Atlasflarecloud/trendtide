"""Artifact path tests."""

# ruff: noqa: I001

from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trendtide.output.artifacts import (
    build_report_dir,
    build_report_prefix,
    latest_report_path,
)


class ArtifactPathTests(unittest.TestCase):
    def test_builds_nested_report_dirs(self) -> None:
        created_at = datetime(2026, 8, 29, 10, 14, 6)

        day_dir = build_report_dir(created_at)
        run_dir = day_dir / "10-14-06"
        prefix = build_report_prefix(created_at)

        self.assertEqual(day_dir, Path("reports/2026-08-29"))
        self.assertEqual(prefix, run_dir / "10-14-06_trendtide_v4_top_tools")
        self.assertTrue(run_dir.exists())

    def test_latest_report_path_searches_recursively(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "2026-08-29" / "10-14-06").mkdir(parents=True)
            (root / "2026-08-29" / "22-41-18").mkdir(parents=True)
            older = root / "2026-08-29" / "10-14-06" / "10-14-06_trendtide_v4_top_tools.md"
            newer = root / "2026-08-29" / "22-41-18" / "22-41-18_trendtide_v4_top_tools.md"
            older.write_text("x", encoding="utf-8")
            newer.write_text("y", encoding="utf-8")

            self.assertEqual(latest_report_path(root), newer)


if __name__ == "__main__":
    unittest.main()
