from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from trendtide.core.filter_v1 import Opportunity
from trendtide.core.seo_metrics import KeywordSeoMetrics
from trendtide.output.export_list import export_opportunities


class ExportListTests(unittest.TestCase):
    def test_scope_uses_geos_from_current_run(self) -> None:
        opportunity = Opportunity(
            keyword="aspect ratio calculator",
            heat_growth=100,
            main_countries=["NZ"],
            opportunity_score=80,
            suggested_slug="/aspect-ratio-calculator",
            seo_title="Aspect Ratio Calculator",
            seo_h1="Aspect Ratio Calculator",
            core_logic="ratio = width / height",
            domain_check_url="https://example.com/domain",
            trends_url="https://example.com/trends",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            prefix = Path(tmpdir) / "report"
            with (
                patch(
                    "trendtide.output.export_list.build_report_prefix",
                    return_value=prefix,
                ),
                patch("trendtide.output.export_list.datetime") as mock_datetime,
            ):
                mock_datetime.now.return_value = datetime(2026, 9, 10, 12, 0, 0)
                paths = export_opportunities([opportunity], trend_geos=["FR", "DE"])

            content = paths[0].read_text(encoding="utf-8")
            metrics_content = paths[1].read_text(encoding="utf-8-sig")

        self.assertIn("Google Trends (FR/DE)", content)
        self.assertNotIn("CA/AU/NZ/GB/US", content)
        self.assertIn("SEO 决策：待补", content)
        self.assertIn("### 下一步", content)
        self.assertIn("intitle_count,monthly_volume,kd", metrics_content)

    def test_complete_metrics_render_example_values_and_decision(self) -> None:
        metric = KeywordSeoMetrics(
            keyword="example calculator",
            intitle_count=120,
            monthly_volume=800,
            kd=18,
        )
        opportunity = Opportunity(
            keyword="example calculator",
            heat_growth=500,
            main_countries=["NZ"],
            source_query="cost calculator",
            source_queries=["cost calculator"],
            opportunity_score=65,
            suggested_slug="/example-calculator",
            seo_title="Example Calculator",
            seo_h1="Example Calculator",
            core_logic="result = input * factor",
            domain_check_url="https://example.com/domain",
            trends_url="https://example.com/trends",
            seo_metrics=metric,
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            prefix = Path(tmpdir) / "report"
            with patch("trendtide.output.export_list.build_report_prefix", return_value=prefix):
                paths = export_opportunities(
                    [opportunity],
                    trend_geos=["NZ"],
                    seo_candidate_pool=[opportunity],
                    imported_metrics={"example calculator": metric},
                )
            content = paths[0].read_text(encoding="utf-8")

        self.assertIn("SEO 决策：谨慎", content)
        self.assertIn("`0.150`", content)
        self.assertIn("`0.177`", content)
        self.assertIn("`-52.6%`", content)
        self.assertIn("`$2,055`", content)
        self.assertNotIn("### 下一步", content)


if __name__ == "__main__":
    unittest.main()
