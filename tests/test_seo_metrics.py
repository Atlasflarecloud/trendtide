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
            monthly_volume=800,
            kd=18,
            click_value_usd=0.1,
        )

        self.assertEqual(metric.estimated_referring_domains, 20)
        self.assertAlmostEqual(metric.estimated_backlink_cost_usd or 0.0, 2055.0, places=1)
        self.assertAlmostEqual(metric.kdroi or 0.0, -52.6, places=1)


if __name__ == "__main__":
    unittest.main()
