"""High-intent scenario seed words for TrendTide."""

SEED_WORDS_BY_CATEGORY: dict[str, list[str]] = {
    "life_calculator": [
        "pregnancy calculator",
        "age calculator",
        "sleep calculator",
        "baby due date calculator",
        "birthday age calculator",
    ],
    "money_calculator": [
        "cost calculator",
        "moving cost calculator",
        "renovation cost calculator",
        "wedding cost calculator",
        "salary after tax calculator",
    ],
    "ratio_calculator": [
        "ratio calculator",
        "aspect ratio calculator",
        "dilution ratio calculator",
        "gear ratio calculator",
        "debt to income ratio calculator",
    ],
    "size_chart": [
        "size chart converter",
        "ring size chart converter",
        "shoe size chart converter",
        "bra size chart calculator",
        "clothing size chart converter",
    ],
    "home_calculator": [
        "paint cost calculator",
        "flooring cost calculator",
        "tile cost calculator",
        "concrete cost calculator",
        "fence cost calculator",
    ],
    "health_calculator": [
        "calorie deficit calculator",
        "protein intake calculator",
        "water intake calculator",
        "macro ratio calculator",
        "pace calculator",
    ],
    "pet_calculator": [
        "dog pregnancy calculator",
        "dog age calculator",
        "cat age calculator",
        "dog crate size calculator",
        "puppy weight calculator",
    ],
}

SEED_WORDS = [seed for seeds in SEED_WORDS_BY_CATEGORY.values() for seed in seeds]


def get_seed_words(limit: int | None = None) -> list[str]:
    """Sample seed categories evenly."""
    if limit is None or limit <= 0 or limit >= len(SEED_WORDS):
        return SEED_WORDS.copy()

    selected: list[str] = []
    # Copy each category into a queue so one category cannot consume the whole limit.
    category_queues = [list(seeds) for seeds in SEED_WORDS_BY_CATEGORY.values()]

    while len(selected) < limit and any(category_queues):
        for queue in category_queues:
            if queue:
                selected.append(queue.pop(0))
                if len(selected) == limit:
                    break
    return selected
