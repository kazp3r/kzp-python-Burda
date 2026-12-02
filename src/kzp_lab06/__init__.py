"""Пакет обробки та аналізу даних меню кафе (ЛР № 6, варіант 5)."""

from .analysis import (
    average_price_by_category,
    cheapest_and_most_expensive,
    quick_menu_items,
    summarize_menu,
    unique_categories,
)
from .errors import DataError
from .loader import load_records
from .reporting import format_report, write_report

__all__ = [
    "DataError",
    "average_price_by_category",
    "cheapest_and_most_expensive",
    "format_report",
    "load_records",
    "quick_menu_items",
    "summarize_menu",
    "unique_categories",
    "write_report",
]
