"""Conventional commit message validation."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CONVENTIONAL_TYPES = {
    "build",
    "chore",
    "ci",
    "docs",
    "feat",
    "fix",
    "perf",
    "refactor",
    "revert",
    "style",
    "test",
}

CONVENTIONAL_RE = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?: (?P<subject>.+)$"
)


def lint_commit_message(message: str) -> list[str]:
    text = message.strip()
    if not text:
        return ["提交信息不能为空。"]

    first_line = text.splitlines()[0].strip()
    if first_line.startswith("Merge ") or first_line.startswith("Revert "):
        return []

    match = CONVENTIONAL_RE.match(first_line)
    if not match:
        return [
            "提交信息需符合 Conventional Commits，例如: feat: add report hierarchy",
        ]

    commit_type = match.group("type")
    if commit_type not in CONVENTIONAL_TYPES:
        return [f"不支持的提交类型: {commit_type}"]

    subject = match.group("subject").strip()
    if len(subject) < 3:
        return ["提交主题太短。"]
    if subject.endswith("."):
        return ["提交主题不要以句号结尾。"]

    return []


def read_message(message_file: Path | None) -> str:
    if message_file is None:
        return sys.stdin.read()
    return message_file.read_text(encoding="utf-8", errors="ignore")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a git commit message.")
    parser.add_argument("message_file", nargs="?", help="Path to a commit message file")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    message_file = Path(args.message_file) if args.message_file else None
    errors = lint_commit_message(read_message(message_file))
    if errors:
        for error in errors:
            print(error)
        print("可用示例: feat: add report hierarchy")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
