from __future__ import annotations

import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.filter_v1 import Opportunity
from services.v2_signals import Evidence, enrich_with_v2_signals


def make_opportunity(score: int = 50) -> Opportunity:
    return Opportunity(
        keyword="example keyword",
        heat_growth=100,
        main_countries=["US"],
        is_new_word="3个月内飙升新词机会",
        source_query="example",
        opportunity_score=score,
        search_intent="信息探索型",
    )


class V2SignalTests(TestCase):
    def test_empty_v2_signals_lower_score_and_add_risk(self) -> None:
        opportunity = make_opportunity(50)

        with patch("services.v2_signals.fetch_hn_evidence", return_value=[]), patch(
            "services.v2_signals.fetch_product_hunt_evidence", return_value=[]
        ), patch("services.v2_signals.fetch_github_trending_evidence", return_value=[]), patch(
            "services.v2_signals.fetch_sitemap_evidence", return_value=[]
        ):
            enriched = enrich_with_v2_signals([opportunity], max_keywords=1)

        self.assertEqual(enriched[0].opportunity_score, 38)
        self.assertEqual(enriched[0].priority, "低")
        self.assertIn("外部验证暂无命中", enriched[0].risk)

    def test_present_v2_signals_increase_score(self) -> None:
        opportunity = make_opportunity(50)
        evidence = [
            Evidence(
                source="hacker_news",
                title="Example keyword launches",
                url="https://example.com",
            )
        ]

        with patch("services.v2_signals.fetch_hn_evidence", return_value=evidence), patch(
            "services.v2_signals.fetch_product_hunt_evidence", return_value=[]
        ), patch("services.v2_signals.fetch_github_trending_evidence", return_value=[]), patch(
            "services.v2_signals.fetch_sitemap_evidence", return_value=[]
        ):
            enriched = enrich_with_v2_signals([opportunity], max_keywords=1)

        self.assertGreater(enriched[0].community_signal_score, 0)
        self.assertGreater(enriched[0].opportunity_score, 50)
