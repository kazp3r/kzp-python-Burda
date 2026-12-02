"""Модуль форматування та запису детермінованого текстового звіту."""

from pathlib import Path


def format_report(summary: dict[str, object]) -> str:
    """Форматує результати аналізу меню у стабільний текстовий звіт."""
    lines = [
        "Звіт по меню кафе (Варіант 5)",
        f"Записів у меню: {summary['total_count']}",
    ]

    categories = list(summary["categories"])
    if categories:
        lines.append(f"Категорії ({len(categories)}): {', '.join(categories)}")
    else:
        lines.append("Категорії (0): немає")

    max_minutes = summary["max_minutes"]
    quick_items = list(summary["quick_items"])
    lines.append(f"Швидкі позиції (<= {max_minutes} хв): {len(quick_items)}")
    for item in quick_items:
        lines.append(
            f"  - {item['name']} [{item['category']}]: "
            f"{float(item['price']):.2f} грн, {int(item['minutes'])} хв"
        )

    averages = dict(summary["average_price_by_category"])
    lines.append("Середня ціна за категоріями:")
    if averages:
        for category, avg_price in sorted(averages.items()):
            lines.append(f"  - {category}: {avg_price:.2f} грн")
    else:
        lines.append("  немає даних")

    cheapest = summary["cheapest"]
    most_expensive = summary["most_expensive"]
    if cheapest is not None and most_expensive is not None:
        lines.append(f"Найдешевша страва: {cheapest['name']} ({float(cheapest['price']):.2f} грн)")
        lines.append(
            f"Найдорожча страва: {most_expensive['name']} "
            f"({float(most_expensive['price']):.2f} грн)"
        )
    else:
        lines.append("Найдешевша страва: немає даних")
        lines.append("Найдорожча страва: немає даних")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює цільовий каталог і записує звіт у файл у кодуванні UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
