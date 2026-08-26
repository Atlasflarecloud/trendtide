"""V2 community and sitemap validation signals."""

from __future__ import annotations

import json
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus, urlencode
from urllib.request import Request, urlopen

from config.settings import (
    V2_COMMUNITY_LIMIT,
    V2_REDDIT_SUBREDDITS,
    V2_REQUEST_TIMEOUT_SECONDS,
    V2_SITEMAP_LIMIT,
    V2_SITEMAP_URLS,
)
from filter_v1 import Opportunity, priority_from_score


HEADERS = {
    "User-Agent": "TrendTide/0.2 (+https://gitee.com/ArcticFox_1/trendtide)",
}


@dataclass(slots=True)
class Evidence:
    source: str
    title: str
    url: str
    created_at: str = ""
    score: int = 0
    note: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def keyword_tokens(keyword: str) -> list[str]:
    return [token for token in keyword.lower().split() if len(token) >= 3]


def title_matches_keyword(title: str, keyword: str) -> bool:
    lowered_title = title.lower()
    tokens = keyword_tokens(keyword)
    if not tokens:
        return False
    return sum(1 for token in tokens if token in lowered_title) >= max(1, min(2, len(tokens)))


def fetch_json(url: str, params: dict) -> dict | None:
    query_url = f"{url}?{urlencode(params)}"
    request = Request(query_url, headers=HEADERS)
    try:
        with urlopen(request, timeout=V2_REQUEST_TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        print(f"V2 信号采集跳过: {url} -> {exc}")
        return None


def fetch_reddit_evidence(keyword: str) -> list[Evidence]:
    evidence: list[Evidence] = []
    subreddits_query = " OR ".join(f"subreddit:{subreddit}" for subreddit in V2_REDDIT_SUBREDDITS)
    query = f'"{keyword}" ({subreddits_query})' if subreddits_query else f'"{keyword}"'
    payload = fetch_json(
        "https://www.reddit.com/search.json",
        {"q": query, "sort": "new", "t": "month", "limit": V2_COMMUNITY_LIMIT},
    )
    if not payload:
        return evidence

    for child in payload.get("data", {}).get("children", []):
        data = child.get("data", {})
        title = str(data.get("title", "")).strip()
        if not title or not title_matches_keyword(title, keyword):
            continue
        permalink = data.get("permalink", "")
        evidence.append(Evidence(
            source="reddit",
            title=title,
            url=f"https://www.reddit.com{permalink}" if permalink else "",
            created_at=str(data.get("created_utc", "")),
            score=int(data.get("score") or 0),
            note=f"r/{data.get('subreddit', '')}",
        ))
    return evidence[:V2_COMMUNITY_LIMIT]


def fetch_hn_evidence(keyword: str) -> list[Evidence]:
    evidence: list[Evidence] = []
    created_after = int((datetime.now(timezone.utc) - timedelta(days=90)).timestamp())
    payload = fetch_json(
        "https://hn.algolia.com/api/v1/search",
        {
            "query": keyword,
            "tags": "story",
            "hitsPerPage": V2_COMMUNITY_LIMIT,
            "numericFilters": f"created_at_i>{created_after}",
        },
    )
    if not payload:
        return evidence

    for hit in payload.get("hits", []):
        title = str(hit.get("title") or hit.get("story_title") or "").strip()
        if not title or not title_matches_keyword(title, keyword):
            continue
        evidence.append(Evidence(
            source="hacker_news",
            title=title,
            url=hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
            created_at=str(hit.get("created_at", "")),
            score=int(hit.get("points") or 0),
            note="HN recent story",
        ))
    return evidence[:V2_COMMUNITY_LIMIT]


def fetch_product_hunt_evidence(keyword: str) -> list[Evidence]:
    evidence: list[Evidence] = []
    text = fetch_sitemap_text("https://www.producthunt.com/feed")
    if not text:
        return evidence
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError:
        return evidence
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        if title_matches_keyword(title, keyword):
            evidence.append(Evidence(
                source="product_hunt",
                title=title,
                url=link,
                created_at=pub_date,
                score=1,
                note="Product Hunt feed",
            ))
        if len(evidence) >= V2_COMMUNITY_LIMIT:
            break
    return evidence


def fetch_github_trending_evidence(keyword: str) -> list[Evidence]:
    evidence: list[Evidence] = []
    text = fetch_sitemap_text("https://github.com/trending")
    if not text:
        return evidence
    lowered = text.lower()
    tokens = keyword_tokens(keyword)
    if tokens and all(token in lowered for token in tokens[: min(2, len(tokens))]):
        evidence.append(Evidence(
            source="github_trending",
            title=f"GitHub Trending page contains tokens for {keyword}",
            url="https://github.com/trending",
            created_at="",
            score=1,
            note="HTML token match",
        ))
    return evidence


def fetch_sitemap_text(url: str) -> str:
    request = Request(url, headers=HEADERS)
    try:
        with urlopen(request, timeout=V2_REQUEST_TIMEOUT_SECONDS) as response:
            return response.read().decode("utf-8", errors="replace")
    except (HTTPError, URLError, TimeoutError) as exc:
        print(f"Sitemap 采集跳过: {url} -> {exc}")
        return ""


def fetch_sitemap_evidence(keyword: str) -> list[Evidence]:
    evidence: list[Evidence] = []
    tokens = keyword_tokens(keyword)
    if not tokens or not V2_SITEMAP_URLS:
        return evidence

    for sitemap_url in V2_SITEMAP_URLS:
        text = fetch_sitemap_text(sitemap_url)
        if not text:
            continue

        try:
            root = ET.fromstring(text.encode("utf-8"))
        except ET.ParseError:
            continue

        for url_node in root.findall(".//{*}url"):
            loc = (url_node.findtext("{*}loc") or "").strip()
            lastmod = (url_node.findtext("{*}lastmod") or "").strip()
            if not loc:
                continue
            normalized = loc.lower().replace("-", " ").replace("_", " ")
            if not all(token in normalized for token in tokens[: min(3, len(tokens))]):
                continue
            evidence.append(Evidence(
                source="sitemap",
                title=loc.rsplit("/", 1)[-1] or loc,
                url=loc,
                created_at=lastmod,
                score=1,
                note=sitemap_url,
            ))
            if len(evidence) >= V2_SITEMAP_LIMIT:
                return evidence

        time.sleep(0.25)

    return evidence


def score_evidence(evidence: list[Evidence], *, per_item: int, cap: int) -> int:
    return min(len(evidence) * per_item + sum(min(item.score, 20) for item in evidence), cap)


def build_google_search_url(keyword: str) -> str:
    return f"https://www.google.com/search?q={quote_plus(keyword)}"


def summarize_v2(opportunity: Opportunity) -> str:
    parts = []
    if opportunity.community_signal_score:
        parts.append(f"社区信号 {opportunity.community_signal_score}")
    if opportunity.sitemap_signal_score:
        parts.append(f"Sitemap 信号 {opportunity.sitemap_signal_score}")
    if not parts:
        return "暂无 V2 外部验证信号，建议先看 Google 搜索前10结果。"
    return "；".join(parts)


def enrich_with_v2_signals(opportunities: list[Opportunity], *, max_keywords: int) -> list[Opportunity]:
    for opportunity in opportunities[:max_keywords]:
        print(f"V2 验证: {opportunity.keyword}")
        community_evidence = [
            *fetch_reddit_evidence(opportunity.keyword),
            *fetch_hn_evidence(opportunity.keyword),
            *fetch_product_hunt_evidence(opportunity.keyword),
            *fetch_github_trending_evidence(opportunity.keyword),
        ]
        sitemap_evidence = fetch_sitemap_evidence(opportunity.keyword)

        opportunity.community_evidence = [item.to_dict() for item in community_evidence]
        opportunity.sitemap_evidence = [item.to_dict() for item in sitemap_evidence]
        opportunity.community_signal_score = score_evidence(community_evidence, per_item=8, cap=30)
        opportunity.sitemap_signal_score = score_evidence(sitemap_evidence, per_item=6, cap=20)
        opportunity.v2_score = min(
            opportunity.opportunity_score
            + opportunity.community_signal_score
            + opportunity.sitemap_signal_score,
            100,
        )
        opportunity.v2_summary = summarize_v2(opportunity)
        opportunity.validation_action = (
            f"Google 搜索前10结果：{build_google_search_url(opportunity.keyword)}；"
            "再复核 Reddit/HN/Sitemap 证据是否指向可持续需求。"
        )
        opportunity.priority = priority_from_score(opportunity.v2_score)

    return sorted(opportunities, key=lambda item: (item.v2_score or item.opportunity_score), reverse=True)
