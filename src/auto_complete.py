"""Google Autocomplete keyword expansion."""

from __future__ import annotations

import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen


AUTOCOMPLETE_ENDPOINT = "https://suggestqueries.google.com/complete/search"


def build_scan_queries(seed: str) -> list[str]:
    queries = [f"{seed} ", f" {seed}"]
    parts = seed.split()
    if len(parts) > 1:
        queries.append(" ".join([parts[0], "", *parts[1:]]))
    return queries


def fetch_google_suggestions(query: str, *, hl: str = "en", gl: str = "us") -> list[str]:
    params = urlencode({"client": "firefox", "q": query, "hl": hl, "gl": gl})
    request = Request(
        f"{AUTOCOMPLETE_ENDPOINT}?{params}",
        headers={"User-Agent": "Mozilla/5.0"},
    )

    try:
        with urlopen(request, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        print(f"Google 联想采集失败: {query!r} -> {exc}")
        return []

    if not isinstance(payload, list) or len(payload) < 2:
        return []
    return [item.strip() for item in payload[1] if isinstance(item, str) and item.strip()]


def collect_autocomplete_keywords(
    seed_words: list[str],
    *,
    limit_per_seed: int = 10,
    sleep_seconds: float = 0.25,
) -> list[str]:
    keywords: dict[str, None] = {}

    for seed in seed_words:
        for query in build_scan_queries(seed):
            for suggestion in fetch_google_suggestions(query):
                keywords[suggestion.lower()] = None
                if len(keywords) >= len(seed_words) * limit_per_seed:
                    break
            time.sleep(sleep_seconds)

    return list(keywords.keys())
