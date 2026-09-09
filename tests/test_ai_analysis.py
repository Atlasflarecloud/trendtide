from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.filter_v1 import Opportunity
from services.ai_analysis import analyze_opportunities


class AIAnalysisTests(unittest.TestCase):
    def test_progress_print_can_be_disabled(self) -> None:
        opportunities = [
            Opportunity(
                keyword=f"keyword {index}",
                heat_growth=100,
                main_countries=["GB"],
                source_query="seed",
                opportunity_score=100 - index,
                search_intent="信息探索型",
            )
            for index in range(10)
        ]

        with patch("services.ai_analysis.AI_PROGRESS_ENABLED", False), patch(
            "builtins.print"
        ) as mock_print:
            analyzed = analyze_opportunities(None, opportunities)

        printed = " ".join(str(call.args[0]) for call in mock_print.call_args_list if call.args)
        self.assertNotIn("AI 建站交付包生成", printed)
        self.assertEqual(analyzed[0].suggested_slug, "/keyword-0")


if __name__ == "__main__":
    unittest.main()
