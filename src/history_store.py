"""Local SQLite history and status tracking."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from filter_v1 import Opportunity


SCHEMA = """
CREATE TABLE IF NOT EXISTS opportunities (
    keyword TEXT PRIMARY KEY,
    first_seen_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL,
    seen_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT '待验证',
    assignee TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    payload_json TEXT NOT NULL
);
"""


class HistoryStore:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.execute(SCHEMA)
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def hydrate(self, opportunities: list[Opportunity]) -> list[Opportunity]:
        for opportunity in opportunities:
            row = self.connection.execute(
                "SELECT first_seen_at, last_seen_at, seen_count, status, assignee, notes FROM opportunities WHERE keyword = ?",
                (opportunity.keyword,),
            ).fetchone()
            if not row:
                continue
            opportunity.first_seen_at = row[0]
            opportunity.last_seen_at = row[1]
            opportunity.seen_count = int(row[2])
            opportunity.status = row[3]
            opportunity.assignee = row[4]
            opportunity.notes = row[5]
        return opportunities

    def upsert(self, opportunities: list[Opportunity]) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        for opportunity in opportunities:
            row = self.connection.execute(
                "SELECT first_seen_at, seen_count, status, assignee, notes FROM opportunities WHERE keyword = ?",
                (opportunity.keyword,),
            ).fetchone()
            if row:
                first_seen_at, seen_count, status, assignee, notes = row
                opportunity.first_seen_at = first_seen_at
                opportunity.seen_count = int(seen_count) + 1
                opportunity.status = status
                opportunity.assignee = assignee
                opportunity.notes = notes
            else:
                opportunity.first_seen_at = now
                opportunity.seen_count = 1
            opportunity.last_seen_at = now

            self.connection.execute(
                """
                INSERT INTO opportunities (
                    keyword, first_seen_at, last_seen_at, seen_count, status, assignee, notes, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(keyword) DO UPDATE SET
                    last_seen_at = excluded.last_seen_at,
                    seen_count = excluded.seen_count,
                    status = excluded.status,
                    assignee = excluded.assignee,
                    notes = excluded.notes,
                    payload_json = excluded.payload_json
                """,
                (
                    opportunity.keyword,
                    opportunity.first_seen_at,
                    opportunity.last_seen_at,
                    opportunity.seen_count,
                    opportunity.status,
                    opportunity.assignee,
                    opportunity.notes,
                    json.dumps(opportunity.to_dict(), ensure_ascii=False),
                ),
            )
        self.connection.commit()

    def list_recent(self, limit: int = 50) -> list[dict]:
        rows = self.connection.execute(
            """
            SELECT keyword, first_seen_at, last_seen_at, seen_count, status, assignee, notes, payload_json
            FROM opportunities
            ORDER BY last_seen_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            {
                "keyword": row[0],
                "first_seen_at": row[1],
                "last_seen_at": row[2],
                "seen_count": row[3],
                "status": row[4],
                "assignee": row[5],
                "notes": row[6],
                "payload": json.loads(row[7]),
            }
            for row in rows
        ]
