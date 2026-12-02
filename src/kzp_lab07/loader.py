"""Завантаження меню кафе з CSV-файлу та перетворення рядків на об'єкти."""

import csv
from pathlib import Path

from .errors import DataError
from .models import Dish, Drink, MenuItem

REQUIRED_COLUMNS = ("name", "category", "price", "weight", "minutes")


def build_menu_item(row: dict[str, str], line_number: int) -> MenuItem:
    """Перетворює один словниковий рядок CSV на екземпляр підтипу MenuItem."""
    try:
        name = (row.get("name") or "").strip()
        category = (row.get("category") or "").strip().upper()
        raw_price = (row.get("price") or "").strip()
        raw_weight = (row.get("weight") or "").strip()
        raw_minutes = (row.get("minutes") or "").strip()

        if not raw_price or not raw_weight or not raw_minutes:
            raise ValueError("Пропущено обов'язкове числове поле")

        price = float(raw_price)
        weight = int(raw_weight)
        minutes = int(raw_minutes)

        if category == "DRINK":
            return Drink(
                name=name,
                category=category,
                price=price,
                weight=weight,
                minutes=minutes,
            )
        if category in {"DISH", "DESSERT"}:
            return Dish(
                name=name,
                category=category,
                price=price,
                weight=weight,
                minutes=minutes,
            )
        raise ValueError(f"Невідома категорія меню: {category!r}")
    except ValueError as error:
        raise DataError(f"Помилка у рядку {line_number}: {error}") from error


def load_menu(csv_path: Path) -> list[MenuItem]:
    """Читає CSV-файл меню кафе та повертає список об'єктів MenuItem."""
    if not csv_path.exists():
        raise DataError(f"Файл не знайдено: {csv_path}")
    if not csv_path.is_file():
        raise DataError(f"Шлях не є файлом: {csv_path}")

    try:
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise DataError(f"CSV-файл порожній або не містить заголовка: {csv_path}")

            normalized_headers = [header.strip() for header in reader.fieldnames if header]
            missing = [col for col in REQUIRED_COLUMNS if col not in normalized_headers]
            if missing:
                raise DataError(f"Відсутні обов'язкові стовпці CSV: {', '.join(missing)}")

            items: list[MenuItem] = []
            for line_number, raw_row in enumerate(reader, start=2):
                if None in raw_row:
                    raise DataError(f"Помилка у рядку {line_number}: зайві значення у CSV")
                cleaned_row = {
                    key.strip(): (value or "") for key, value in raw_row.items() if key is not None
                }
                if not any(value.strip() for value in cleaned_row.values()):
                    continue
                items.append(build_menu_item(cleaned_row, line_number))
            return items
    except UnicodeDecodeError as error:
        raise DataError(f"Помилка кодування UTF-8 у файлі {csv_path}: {error}") from error
    except csv.Error as error:
        raise DataError(f"Помилка синтаксису CSV у файлі {csv_path}: {error}") from error
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл {csv_path}: {error}") from error
