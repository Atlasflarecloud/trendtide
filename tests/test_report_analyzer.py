from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.seo_metrics import KeywordSeoMetrics
from services.report_analyzer import commercial_rows, load_metrics, sort_rows


class ReportAnalyzerTests(unittest.TestCase):
    def test_load_metrics_supports_cpc_alias(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "metrics.csv"
            with path.open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "keyword",
                        "intitle_count",
                        "monthly_volume",
                        "kd",
                        "cpc",
                    ],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "keyword": "remove background",
                        "intitle_count": "3",
                        "monthly_volume": "120",
                        "kd": "12",
                        "cpc": "2.4",
                    }
                )

            metrics = load_metrics(path)

        metric = metrics["remove background"]
        self.assertEqual(metric.cpc, 2.4)
        self.assertTrue(metric.is_commercial_candidate())

    def test_sort_rows_prioritizes_commercial_candidates(self) -> None:
        rows = [
            {"关键词": "hot noncommercial", "优先级": "高", "机会分": 90, "热点风险分": 0},
            {"关键词": "cheap commercial", "优先级": "高", "机会分": 50, "热点风险分": 0},
        ]
        metrics = {
            "hot noncommercial": KeywordSeoMetrics(
                keyword="hot noncommercial",
                monthly_volume=100,
                kd=40,
                click_value_usd=2.5,
            ),
            "cheap commercial": KeywordSeoMetrics(
                keyword="cheap commercial",
                monthly_volume=100,
                kd=12,
                click_value_usd=2.5,
            ),
        }

        sorted_rows = sort_rows(rows, metrics)

        self.assertEqual(sorted_rows[0]["关键词"], "cheap commercial")
        self.assertEqual(commercial_rows(rows, metrics)[0]["keyword"], "cheap commercial")


if __name__ == "__main__":
    unittest.main()
