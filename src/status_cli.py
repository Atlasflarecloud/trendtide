"""Update opportunity status in the local history database."""

from __future__ import annotations

import argparse

from config.settings import HISTORY_DB_PATH
from history_store import HistoryStore


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Update TrendTide opportunity status.")
    parser.add_argument("keyword", help="Opportunity keyword")
    parser.add_argument("--status", default="待验证", help="待验证 / 已建站 / 已放弃 / 持续观察")
    parser.add_argument("--assignee", default="", help="Owner name")
    parser.add_argument("--notes", default="", help="Short notes")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    store = HistoryStore(HISTORY_DB_PATH)
    store.connection.execute(
        """
        UPDATE opportunities
        SET status = ?, assignee = ?, notes = ?
        WHERE keyword = ?
        """,
        (args.status, args.assignee, args.notes, args.keyword),
    )
    store.connection.commit()
    changed = store.connection.total_changes
    store.close()
    if changed:
        print(f"状态已更新: {args.keyword} -> {args.status}")
    else:
        print(f"未找到关键词: {args.keyword}")


if __name__ == "__main__":
    main()
