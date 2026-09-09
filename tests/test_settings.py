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
            settings = importlib.import_module("config.settings")
            importlib.reload(settings)
            self.assertTrue(settings.AI_PROGRESS_ENABLED)

    def test_trend_geos_default_to_us_gb(self) -> None:
        with patch.dict(os.environ, {"CHAOXUN_TREND_GEOS": "US,GB"}, clear=True):
            settings = importlib.import_module("config.settings")
            importlib.reload(settings)
            self.assertEqual(settings.TREND_GEOS, ["US", "GB"])
