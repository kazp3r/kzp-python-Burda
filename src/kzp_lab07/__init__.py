"""Публічний API пакета kzp_lab07 для об'єктної обробки меню кафе."""

from .analysis import (
    average_preparation_score,
    average_price_by_category,
    extract_categories,
    filter_quick_items,
    highest_preparation_score_item,
    summarize_menu,
)
from .errors import DataError
from .loader import build_menu_item, load_menu
from .models import Dish, Drink, MenuItem, MenuItemProtocol, MenuSummary
from .reporting import ReportFileWriter, format_report, write_report

__all__ = [
    "DataError",
    "Dish",
    "Drink",
    "MenuItem",
    "MenuItemProtocol",
    "MenuSummary",
    "ReportFileWriter",
    "average_preparation_score",
    "average_price_by_category",
    "build_menu_item",
    "extract_categories",
    "filter_quick_items",
    "format_report",
    "highest_preparation_score_item",
    "load_menu",
    "summarize_menu",
    "write_report",
]
