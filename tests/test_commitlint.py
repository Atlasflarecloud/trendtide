"""Commit lint tests."""

# ruff: noqa: I001

from __future__ import annotations

import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from trendtide.devtools.commitlint import lint_commit_message


class CommitLintTests(unittest.TestCase):
    def test_accepts_conventional_commit(self) -> None:
        self.assertEqual(lint_commit_message("feat: add report hierarchy"), [])

    def test_accepts_scope_and_breaking_change(self) -> None:
        self.assertEqual(lint_commit_message("fix(core)!: handle empty rows"), [])

    def test_rejects_plain_sentence(self) -> None:
        self.assertTrue(lint_commit_message("update the project"))

    def test_rejects_unknown_type(self) -> None:
        self.assertTrue(lint_commit_message("feature: add hooks"))


if __name__ == "__main__":
    unittest.main()
