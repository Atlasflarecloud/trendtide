from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from trendtide.orchestration.pipeline import RunCache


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


if __name__ == "__main__":
    unittest.main()
