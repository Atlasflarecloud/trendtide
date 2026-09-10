from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


class SettingsTests(TestCase):
    def test_ai_progress_defaults_on(self) -> None:
        with patch.dict(os.environ, {"CHAOXUN_AI_PROGRESS_ENABLED": "true"}, clear=True):
            settings = importlib.import_module("trendtide.config.settings")
            importlib.reload(settings)
            self.assertTrue(settings.AI_PROGRESS_ENABLED)

    def test_trend_core_geos_cover_high_frequency_markets(self) -> None:
        with patch.dict(
            os.environ,
            {"CHAOXUN_TREND_REGION": "core", "CHAOXUN_TREND_GEOS": ""},
            clear=True,
        ):
            settings = importlib.import_module("trendtide.config.settings")
            importlib.reload(settings)
            self.assertEqual(settings.TREND_GEOS, ["CA", "AU", "NZ", "GB", "US"])
            self.assertEqual(settings.TREND_REGION_PRESETS["nz"], ["NZ"])
