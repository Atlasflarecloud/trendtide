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


if __name__ == "__main__":
    unittest.main()
