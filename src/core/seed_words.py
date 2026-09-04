"""High-purity seed words for TrendTide."""

SEED_WORDS_BY_CATEGORY: dict[str, list[str]] = {
    "calculator": [
        "calculator",
        "mortgage calculator",
        "loan calculator",
        "salary calculator",
        "tax calculator",
        "vat calculator",
        "roi calculator",
        "margin calculator",
    ],
    "converter": [
        "converter",
        "unit converter",
        "currency converter",
        "pdf converter",
        "image converter",
        "json converter",
        "csv converter",
    ],
    "formatter": [
        "formatter",
        "json formatter",
        "csv formatter",
        "yaml formatter",
        "xml formatter",
        "code formatter",
        "text formatter",
    ],
    "generator": [
        "generator",
        "password generator",
        "qr code generator",
        "invoice generator",
        "slug generator",
        "username generator",
    ],
    "checker": [
        "checker",
        "grammar checker",
        "plagiarism checker",
        "readability checker",
        "seo checker",
        "broken link checker",
    ],
    "humanizer": [
        "humanizer",
        "ai humanizer",
        "text humanizer",
        "paraphraser",
        "rewrite tool",
    ],
    "validator": [
        "validator",
        "email validator",
        "json validator",
        "password strength checker",
        "domain checker",
    ],
    "extractor": [
        "extractor",
        "text extractor",
        "metadata extractor",
        "image metadata extractor",
    ],
}

SEED_WORDS = [seed for seeds in SEED_WORDS_BY_CATEGORY.values() for seed in seeds]


def get_seed_words(limit: int | None = None) -> list[str]:
    if limit is None or limit <= 0:
        return SEED_WORDS.copy()
    return SEED_WORDS[:limit]

