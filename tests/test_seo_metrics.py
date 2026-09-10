from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trendtide.core.seo_metrics import KeywordSeoMetrics


class SeoMetricsTests(unittest.TestCase):
    def test_estimated_backlink_cost_uses_kd_bands(self) -> None:
        metric = KeywordSeoMetrics(
            keyword="keyword",
            intitle_count=120,
            monthly_volume=800,
            kd=18,
            click_value_usd=0.1,
        )

        self.assertEqual(metric.estimated_referring_domains, 20)
        self.assertAlmostEqual(metric.estimated_backlink_cost_usd or 0.0, 2055.0, places=1)
        self.assertAlmostEqual(metric.kdroi or 0.0, -52.6, places=1)
        self.assertEqual(metric.decision, "谨慎")

    def test_zero_intitle_is_valid_low_competition_data(self) -> None:
        metric = KeywordSeoMetrics(
            keyword="zero competition calculator",
            intitle_count=0,
            monthly_volume=500,
            kd=5,
        )

        self.assertEqual(metric.kgr, 0)
        self.assertEqual(metric.ekgr, 0)
        self.assertTrue(metric.is_complete)

    def test_decision_levels(self) -> None:
        cases = [
            (
                KeywordSeoMetrics(
                    keyword="priority",
                    intitle_count=1,
                    monthly_volume=20_000,
                    kd=1,
                ),
                "优先",
            ),
            (
                KeywordSeoMetrics(
                    keyword="review",
                    intitle_count=100,
                    monthly_volume=1_000,
                    kd=10,
                ),
                "复核",
            ),
            (KeywordSeoMetrics(keyword="missing", intitle_count=10), "待补"),
            (
                KeywordSeoMetrics(
                    keyword="cautious",
                    intitle_count=120,
                    monthly_volume=800,
                    kd=18,
                ),
                "谨慎",
            ),
        ]

        for metric, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(metric.decision, expected)


if __name__ == "__main__":
    unittest.main()
