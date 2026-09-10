"""Boundary-aware matching for configurable keyword lists."""

from __future__ import annotations

import re
from collections.abc import Iterable

KeywordPattern = tuple[str, re.Pattern[str]]


def normalize_keyword_term(value: str) -> str:
    return " ".join(value.strip().lower().split())


def compile_keyword_patterns(terms: Iterable[str]) -> list[KeywordPattern]:
    patterns: list[KeywordPattern] = []
    seen: set[str] = set()

    for value in terms:
        term = normalize_keyword_term(value)
        if not term or term in seen:
            continue
        seen.add(term)

        parts = term.split()
        expression = r"\s+".join(re.escape(part) for part in parts)
        if term[0].isalnum():
            expression = rf"(?<![a-z0-9]){expression}"
        if term[-1].isalnum():
            expression = rf"{expression}(?![a-z0-9])"
        patterns.append((term, re.compile(expression, re.IGNORECASE)))

    return patterns


def find_keyword_matches(keyword: str, patterns: Iterable[KeywordPattern]) -> list[str]:
    return [term for term, pattern in patterns if pattern.search(keyword)]


def matches_any_keyword(keyword: str, patterns: Iterable[KeywordPattern]) -> bool:
    return any(pattern.search(keyword) for _, pattern in patterns)
