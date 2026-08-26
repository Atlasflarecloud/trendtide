"""Webhook notifications for high-priority opportunities."""

from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config.settings import NOTIFY_MIN_PRIORITY, NOTIFY_WEBHOOK_URL
from filter_v1 import Opportunity


PRIORITY_ORDER = {"低": 0, "中": 1, "高": 2}


def should_notify(item: Opportunity) -> bool:
    return PRIORITY_ORDER.get(item.priority, 0) >= PRIORITY_ORDER.get(NOTIFY_MIN_PRIORITY, 2)


def send_notification(opportunities: list[Opportunity]) -> None:
    if not NOTIFY_WEBHOOK_URL:
        return

    selected = [item for item in opportunities if should_notify(item)]
    if not selected:
        return

    lines = [
        f"- [{item.priority}] {item.keyword} / score={item.v2_score or item.opportunity_score} / {item.v2_summary}"
        for item in selected[:10]
    ]
    payload = {
        "msg_type": "text",
        "content": {"text": "TrendTide 今日高优先级机会\n" + "\n".join(lines)},
        "text": "TrendTide 今日高优先级机会\n" + "\n".join(lines),
    }
    request = Request(
        NOTIFY_WEBHOOK_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=8):
            print(f"Webhook 推送完成: {len(selected[:10])} 条")
    except (HTTPError, URLError, TimeoutError) as exc:
        print(f"Webhook 推送失败，已跳过: {exc}")
