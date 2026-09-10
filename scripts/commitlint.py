"""Command-line wrapper for commit linting."""

# ruff: noqa: I001

from __future__ import annotations

import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trendtide.devtools.commitlint import main


if __name__ == "__main__":
    raise SystemExit(main())
