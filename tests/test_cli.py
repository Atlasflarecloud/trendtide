from __future__ import annotations

import sys
import unittest
from unittest.mock import patch

from trendtide.cli.run_cli import parse_args


class CliTests(unittest.TestCase):
    def test_new_zealand_region_is_available(self) -> None:
        with patch.object(sys, "argv", ["trendtide", "--region", "nz"]):
            args = parse_args()

        self.assertEqual(args.region, "nz")
        self.assertEqual(args.geos, "")

    def test_custom_geos_are_preserved_for_main(self) -> None:
        with patch.object(sys, "argv", ["trendtide", "--geos", "FR,DE"]):
            args = parse_args()

        self.assertEqual(args.geos, "FR,DE")

    def test_seo_metrics_path_is_parsed(self) -> None:
        with patch.object(
            sys,
            "argv",
            ["trendtide", "--seo-metrics", "reports/metrics.csv"],
        ):
            args = parse_args()

        self.assertEqual(args.seo_metrics, "reports/metrics.csv")


if __name__ == "__main__":
    unittest.main()
