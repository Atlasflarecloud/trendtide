from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from trendtide.core.seo_metrics_csv import (
    CSV_FIELDS,
    SeoMetricsCsvError,
    load_seo_metrics_csv,
    write_seo_metrics_template,
)


class SeoMetricsCsvTests(unittest.TestCase):
    def test_template_round_trip_preserves_manual_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "metrics.csv"
            write_seo_metrics_template(path, ["Example Calculator"])

            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
            rows[0].update(
                intitle_count="120",
                monthly_volume="800",
                kd="18",
                click_value_usd="0.1",
            )
            with path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
                writer.writeheader()
                writer.writerows(rows)

            metric = load_seo_metrics_csv(path)["example calculator"]

        self.assertEqual(metric.intitle_count, 120)
        self.assertEqual(metric.monthly_volume, 800)
        self.assertEqual(metric.kd, 18)
        self.assertAlmostEqual(metric.kgr or 0, 0.15)
        self.assertAlmostEqual(metric.ekgr or 0, 0.177)
        self.assertAlmostEqual(metric.kdroi or 0, -52.6, places=1)

    def test_invalid_values_report_line_and_field(self) -> None:
        invalid_rows = [
            ("x,abc,800,18,,0.1", "第 2 行 intitle_count"),
            ("x,1,0,18,,0.1", "第 2 行 monthly_volume"),
            ("x,1,800,101,,0.1", "第 2 行 kd"),
            ("x,1,800,18,0,0.1", "第 2 行 backlink_cost_usd"),
            ("x,1,800,18,,0", "第 2 行 click_value_usd"),
        ]

        for row, expected in invalid_rows:
            with self.subTest(row=row), tempfile.TemporaryDirectory() as tmpdir:
                path = Path(tmpdir) / "metrics.csv"
                path.write_text(",".join(CSV_FIELDS) + "\n" + row + "\n", encoding="utf-8")
                with self.assertRaisesRegex(SeoMetricsCsvError, expected):
                    load_seo_metrics_csv(path)

    def test_duplicate_keyword_is_rejected_after_normalization(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "metrics.csv"
            path.write_text(
                ",".join(CSV_FIELDS)
                + "\nExample  Calculator,1,100,10,,0.1\nexample calculator,2,200,20,,0.1\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(SeoMetricsCsvError, "第 3 行 keyword 重复"):
                load_seo_metrics_csv(path)


if __name__ == "__main__":
    unittest.main()
