from __future__ import annotations

import sys
import types
import unittest
from pathlib import Path
from typing import ClassVar
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import trendtide.core.trend_crawl as trend_crawl


class FakeRising:
    def __init__(self, rows: list[dict]):
        self._rows = rows

    def iterrows(self):
        yield from enumerate(self._rows)


class FakeTrendReq:
    calls: ClassVar[list[tuple[str, tuple[str, ...]]]] = []

    def __init__(self, *args, **kwargs):
        self.last_batch: tuple[str, ...] = ()

    def build_payload(self, batch, timeframe, geo):
        self.last_batch = tuple(batch)
        FakeTrendReq.calls.append((geo, self.last_batch))
        if geo == "DE" and self.last_batch == ("gamma", "delta"):
            raise Exception("The request failed: Google returned a response with code 429")

    def related_queries(self):
        if not self.last_batch:
            return {}
        seed = self.last_batch[0]
        return {
            seed: {
                "rising": FakeRising(
                    [{"query": f"{seed} rising", "value": 10}],
                )
            }
        }


class TrendCrawlTests(unittest.TestCase):
    def test_429_skips_remaining_batches_for_same_geo(self) -> None:
        fake_request = types.ModuleType("pytrends.request")
        fake_request.TrendReq = FakeTrendReq
        fake_pkg = types.ModuleType("pytrends")
        fake_pkg.request = fake_request

        FakeTrendReq.calls = []
        keywords = ["alpha", "beta", "gamma", "delta", "epsilon"]

        with (
            patch.dict(
                sys.modules,
                {"pytrends": fake_pkg, "pytrends.request": fake_request},
            ),
            patch.object(trend_crawl, "TREND_GEOS", ["DE", "FR"]),
            patch.object(trend_crawl, "TREND_TIMEFRAME", "now 7-d"),
            patch.object(trend_crawl, "TREND_SLEEP_SECONDS", 0),
            patch.object(trend_crawl, "TREND_429_COOLDOWN_SECONDS", 0),
            patch.object(trend_crawl, "TRENDS_ENABLED", True),
        ):
            result = trend_crawl.collect_rising_trends(keywords, batch_size=2)

        self.assertEqual(
            FakeTrendReq.calls,
            [
                ("DE", ("alpha", "beta")),
                ("DE", ("gamma", "delta")),
                ("FR", ("alpha", "beta")),
                ("FR", ("gamma", "delta")),
                ("FR", ("epsilon",)),
            ],
        )
        self.assertEqual(len(result), 3)
        self.assertTrue(any(item.keyword == "alpha rising" for item in result))


if __name__ == "__main__":
    unittest.main()
