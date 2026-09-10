from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from trendtide.core.filter_v1 import Opportunity
from trendtide.core.seo_metrics import KeywordSeoMetrics
from trendtide.orchestration.pipeline import RunCache, apply_seo_metrics


class RunCacheTests(unittest.TestCase):
    def test_cache_requires_matching_geos_and_timeframe(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            cache = RunCache(Path(tmpdir) / "cache.json")
            cache.save_seed(
                "cost calculator",
                autocomplete_keywords=["moving cost calculator"],
                rising_trends=[],
                trend_geos=["US", "NZ"],
                trend_timeframe="now 7-d",
            )

            self.assertIsNotNone(
                cache.get_seed(
                    "cost calculator",
                    trend_geos=["NZ", "US"],
                    trend_timeframe="now 7-d",
                )
            )
            self.assertIsNone(
                cache.get_seed(
                    "cost calculator",
                    trend_geos=["US"],
                    trend_timeframe="now 7-d",
                )
            )
            self.assertIsNone(
                cache.get_seed(
                    "cost calculator",
                    trend_geos=["NZ", "US"],
                    trend_timeframe="today 3-m",
                )
            )

    def test_seo_metrics_reorder_within_trend_candidate_pool(self) -> None:
        opportunities = [
            Opportunity("missing calculator tool", 100, ["US"], opportunity_score=90),
            Opportunity("cautious calculator tool", 100, ["US"], opportunity_score=80),
            Opportunity("priority calculator tool", 100, ["US"], opportunity_score=40),
            Opportunity("review calculator tool", 100, ["US"], opportunity_score=30),
        ]
        metrics = {
            "cautious calculator tool": KeywordSeoMetrics(
                "cautious calculator tool", intitle_count=120, monthly_volume=800, kd=18
            ),
            "priority calculator tool": KeywordSeoMetrics(
                "priority calculator tool", intitle_count=1, monthly_volume=20_000, kd=1
            ),
            "review calculator tool": KeywordSeoMetrics(
                "review calculator tool", intitle_count=100, monthly_volume=1_000, kd=10
            ),
        }

        ranked, matched = apply_seo_metrics(opportunities, metrics)

        self.assertEqual(matched, 3)
        self.assertEqual(
            [item.keyword for item in ranked],
            [
                "priority calculator tool",
                "review calculator tool",
                "missing calculator tool",
                "cautious calculator tool",
            ],
        )
        self.assertEqual([item.opportunity_score for item in ranked], [40, 30, 90, 80])

    def test_without_metrics_preserves_trend_order(self) -> None:
        opportunities = [
            Opportunity("first calculator tool", 100, ["US"], opportunity_score=90),
            Opportunity("second calculator tool", 100, ["US"], opportunity_score=50),
        ]

        ranked, matched = apply_seo_metrics(opportunities)

        self.assertEqual(matched, 0)
        self.assertEqual(
            [item.keyword for item in ranked], [item.keyword for item in opportunities]
        )
        self.assertTrue(all(item.seo_metrics.decision == "待补" for item in ranked))
    def test_empty_imported_metrics_preserve_trend_order(self) -> None:
        opportunities = [
            Opportunity("first calculator tool", 100, ["US"], opportunity_score=90),
            Opportunity("second calculator tool", 100, ["US"], opportunity_score=50),
        ]

        ranked, matched = apply_seo_metrics(opportunities, {})

        self.assertEqual(matched, 0)
        self.assertEqual(
            [item.keyword for item in ranked], [item.keyword for item in opportunities]
        )
        self.assertTrue(all(item.seo_metrics.decision == "待补" for item in ranked))


if __name__ == "__main__":
    unittest.main()
