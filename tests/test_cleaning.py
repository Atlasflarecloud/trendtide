from __future__ import annotations

import sys
from pathlib import Path
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.cleaning import apply_data_cleaning
from core.filter_v1 import Opportunity, build_opportunities
from core.trend_crawl import RisingTrend


class CleaningTests(unittest.TestCase):
    def test_cleaning_marks_noise_and_reduces_score(self) -> None:
        opportunity = Opportunity(
            keyword="wordle 1894 answer",
            heat_growth=100,
            main_countries=["GB"],
            is_new_word="7天Rising候选新词",
            source_query="wordle",
            opportunity_score=60,
        )

        cleaned = apply_data_cleaning([opportunity])

        self.assertEqual(cleaned[0].keyword, "wordle 1894 answer")
        self.assertIn("answer_key", cleaned[0].cleanup_flags or [])
        self.assertGreater(cleaned[0].cleanup_risk_score, 0)
        self.assertLess(cleaned[0].opportunity_score, 60)

    def test_source_queries_are_preserved_during_cleaning(self) -> None:
        opportunity = Opportunity(
            keyword="midjourney",
            heat_growth=100,
            main_countries=["FR"],
            is_new_word="7天Rising候选新词",
            source_query="ai studio",
            source_queries=["ai studio", "ai image generator"],
            opportunity_score=80,
        )

        cleaned = apply_data_cleaning([opportunity])

        self.assertEqual(cleaned[0].source_queries, ["ai studio", "ai image generator"])
        self.assertEqual(cleaned[0].source_query, "ai studio")

    def test_build_opportunities_merges_duplicate_sources(self) -> None:
        opportunities = build_opportunities(
            autocomplete_keywords=[],
            rising_trends=[
                RisingTrend(
                    keyword="midjourney",
                    source_query="ai studio",
                    rising_value=100,
                    heat="100",
                    countries=["FR"],
                ),
                RisingTrend(
                    keyword="midjourney",
                    source_query="ai image generator",
                    rising_value=120,
                    heat="120",
                    countries=["DE"],
                ),
            ],
        )

        self.assertEqual(len(opportunities), 1)
        self.assertEqual(opportunities[0].source_queries, ["ai studio", "ai image generator"])
        self.assertEqual(opportunities[0].main_countries, ["FR", "DE"])
        self.assertEqual(opportunities[0].heat_growth, 120)


if __name__ == "__main__":
    unittest.main()
