from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trendtide.core.cleaning import apply_data_cleaning, clean_opportunity
from trendtide.core.filter_v1 import Opportunity, build_opportunities
from trendtide.core.keyword_matching import compile_keyword_patterns, find_keyword_matches
from trendtide.core.trend_crawl import RisingTrend


class CleaningTests(unittest.TestCase):
    def test_cleaning_marks_noise_and_reduces_score(self) -> None:
        opportunity = Opportunity(
            keyword="json converter near me",
            heat_growth=100,
            main_countries=["GB"],
            source_query="json converter",
            opportunity_score=60,
        )

        cleaned = apply_data_cleaning([opportunity])

        self.assertEqual(cleaned[0].keyword, "json converter near me")
        self.assertIn("local_intent", cleaned[0].cleanup_flags or [])
        self.assertGreater(cleaned[0].cleanup_risk_score, 0)
        self.assertLess(cleaned[0].opportunity_score, 60)

    def test_source_queries_are_preserved_during_cleaning(self) -> None:
        opportunity = Opportunity(
            keyword="image prompt generator",
            heat_growth=100,
            main_countries=["FR"],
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
                    keyword="image prompt generator",
                    source_query="ai studio",
                    rising_value=100,
                    heat="100",
                    countries=["FR"],
                ),
                RisingTrend(
                    keyword="image prompt generator",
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

    def test_configured_terms_match_complete_words_only(self) -> None:
        patterns = compile_keyword_patterns(["war", "ep ", "breaking news"])

        self.assertEqual(find_keyword_matches("war cost calculator", patterns), ["war"])
        self.assertEqual(find_keyword_matches("episode ep 2 calculator", patterns), ["ep"])
        self.assertEqual(
            find_keyword_matches("breaking   news tracker", patterns), ["breaking news"]
        )
        self.assertEqual(find_keyword_matches("software cost calculator", patterns), [])
        self.assertEqual(find_keyword_matches("step calorie calculator", patterns), [])

    def test_blacklist_does_not_drop_substring_collisions(self) -> None:
        for keyword in ["software cost calculator", "step calorie calculator"]:
            opportunity = Opportunity(
                keyword=keyword,
                heat_growth=100,
                main_countries=["US"],
                opportunity_score=50,
            )
            self.assertIsNotNone(clean_opportunity(opportunity))


if __name__ == "__main__":
    unittest.main()
