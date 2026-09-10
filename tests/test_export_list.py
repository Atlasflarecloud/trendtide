from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from trendtide.core.filter_v1 import Opportunity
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

        self.assertIn("Google Trends (FR/DE)", content)
        self.assertNotIn("CA/AU/NZ/GB/US", content)


if __name__ == "__main__":
    unittest.main()
