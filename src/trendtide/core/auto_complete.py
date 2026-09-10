"""Google Autocomplete keyword expansion."""

from __future__ import annotations

import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from trendtide.config.settings import AUTOCOMPLETE_RETRIES, AUTOCOMPLETE_TIMEOUT_SECONDS

AUTOCOMPLETE_ENDPOINT = "https://suggestqueries.google.com/complete/search"
REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}


def build_scan_queries(seed: str) -> list[str]:
    queries = [f"{seed} ", f" {seed}"]
    parts = seed.split()
    if len(parts) > 1:
        queries.append(" ".join([parts[0], "", *parts[1:]]))
    return queries


def fetch_google_suggestions(
    query: str,
    *,
    hl: str = "en",
    gl: str = "us",
    timeout_seconds: float = AUTOCOMPLETE_TIMEOUT_SECONDS,
    retries: int = AUTOCOMPLETE_RETRIES,
) -> list[str]:
    params = urlencode({"client": "firefox", "q": query, "hl": hl, "gl": gl})
    request = Request(f"{AUTOCOMPLETE_ENDPOINT}?{params}", headers=REQUEST_HEADERS)

    for attempt in range(1, retries + 1):
        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
            break
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt >= retries:
                print(f"Google 联想采集跳过: {query!r} -> {exc}")
                return []
            time.sleep(0.5 * attempt)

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
        seed_count = 0
        for query in build_scan_queries(seed):
            for suggestion in fetch_google_suggestions(query):
                if suggestion.lower() in keywords:
                    continue
                keywords[suggestion.lower()] = None
                seed_count += 1
                if seed_count >= limit_per_seed:
                    break
            if seed_count >= limit_per_seed:
                break
            time.sleep(sleep_seconds)

    return list(keywords.keys())
