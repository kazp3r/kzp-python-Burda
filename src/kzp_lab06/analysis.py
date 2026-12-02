"""Модуль аналізу записів меню кафе за списками, множинами та словниками."""

from collections.abc import Iterable


def quick_menu_items(
    records: Iterable[dict[str, object]],
    max_minutes: int = 20,
) -> list[dict[str, object]]:
    """Відбирає позиції меню з часом приготування до max_minutes хвилин включно."""
    return [record for record in records if int(record["minutes"]) <= max_minutes]


def unique_categories(records: Iterable[dict[str, object]]) -> set[str]:
    """Повертає множину унікальних категорій меню."""
    return {str(record["category"]) for record in records}


def average_price_by_category(records: list[dict[str, object]]) -> dict[str, float]:
    """Обчислює середню ціну страв за кожною категорією у відсортованому порядку."""
    categories = unique_categories(records)
    averages: dict[str, float] = {}
    for category in sorted(categories):
        prices = [float(record["price"]) for record in records if record["category"] == category]
        averages[category] = sum(prices) / len(prices)
    return averages


def cheapest_and_most_expensive(
    records: list[dict[str, object]],
) -> tuple[dict[str, object] | None, dict[str, object] | None]:
    """Повертає пару (найдешевша позиція, найдорожча позиція) або (None, None)."""
    if not records:
        return None, None
    cheapest = min(records, key=lambda record: float(record["price"]))
    most_expensive = max(records, key=lambda record: float(record["price"]))
    return cheapest, most_expensive


def summarize_menu(
    records: list[dict[str, object]],
    *metrics: str,
    max_minutes: int = 20,
    **labels: str,
) -> dict[str, object]:
    """Формує зведений аналіз меню та довільні сумарні метрики для швидких страв."""
    selected = quick_menu_items(records, max_minutes=max_minutes)
    cheapest, most_expensive = cheapest_and_most_expensive(records)
    allowed_fields = {"price", "weight", "minutes"}

    result: dict[str, object] = {
        "total_count": len(records),
        "max_minutes": max_minutes,
        "quick_count": len(selected),
        "quick_items": selected,
        "categories": sorted(unique_categories(records)),
        "average_price_by_category": average_price_by_category(records),
        "cheapest": cheapest,
        "most_expensive": most_expensive,
    }

    for metric in metrics:
        if metric not in allowed_fields and (
            not records or any(metric not in record for record in records)
        ):
            raise ValueError(f"Невідома метрика: {metric}")
        label = labels.get(metric, metric)
        result[label] = sum(float(record[metric]) for record in selected)

    return result
