"""Обчислення показників меню кафе через спільний протокол без перевірок підтипів."""

from collections.abc import Sequence

from .models import MenuItem, MenuItemProtocol, MenuSummary


def filter_quick_items(
    items: Sequence[MenuItemProtocol],
    max_minutes: int = 20,
) -> list[MenuItemProtocol]:
    """Повертає позиції меню, час приготування яких не перевищує max_minutes."""
    return [item for item in items if item.minutes <= max_minutes]


def extract_categories(items: Sequence[MenuItemProtocol]) -> set[str]:
    """Повертає множину унікальних категорій меню."""
    return {item.category for item in items}


def average_price_by_category(items: Sequence[MenuItemProtocol]) -> dict[str, float]:
    """Обчислює середню ціну позицій для кожної категорії."""
    totals: dict[str, float] = {}
    counts: dict[str, int] = {}
    for item in items:
        totals[item.category] = totals.get(item.category, 0.0) + item.price
        counts[item.category] = counts.get(item.category, 0) + 1
    return {category: round(totals[category] / counts[category], 2) for category in sorted(totals)}


def average_preparation_score(items: Sequence[MenuItemProtocol]) -> float:
    """Обчислює середній поліморфний індекс приготування для всіх позицій."""
    if not items:
        return 0.0
    total_score = sum(item.preparation_score() for item in items)
    return round(total_score / len(items), 2)


def highest_preparation_score_item(
    items: Sequence[MenuItemProtocol],
) -> MenuItemProtocol | None:
    """Повертає позицію з найбільшим індексом приготування або None для порожнього входу."""
    return max(items, key=lambda item: item.preparation_score(), default=None)


def summarize_menu(
    items: Sequence[MenuItem],
    max_minutes: int = 20,
    *extra_categories: str,
    **thresholds: int,
) -> MenuSummary:
    """Формує незмінний підсумок аналізу меню кафе."""
    effective_minutes = thresholds.get("max_minutes", max_minutes)
    quick = filter_quick_items(items, max_minutes=effective_minutes)
    categories = sorted(
        extract_categories(items) | {cat.strip().upper() for cat in extra_categories}
    )
    averages = average_price_by_category(items)

    cheapest = min(items, key=lambda item: (item.price, item.name), default=None)
    most_expensive = max(items, key=lambda item: (item.price, item.name), default=None)

    quick_descriptions = tuple(
        f"{item.name} [{item.category}]: {item.price:.2f} грн, {item.minutes} хв" for item in quick
    )

    return MenuSummary(
        total_items=len(items),
        categories=tuple(categories),
        quick_items=quick_descriptions,
        average_price_by_category=tuple(averages.items()),
        cheapest_item=cheapest,
        most_expensive_item=most_expensive,
        average_preparation_score=average_preparation_score(items),
    )
