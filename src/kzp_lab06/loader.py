"""Модуль читання та валідації CSV-файлів меню кафе."""

import csv
import math
from pathlib import Path

from .errors import DataError

REQUIRED_FIELDS = {"name", "category", "price", "weight", "minutes"}


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає CSV-файл меню кафе у UTF-8 та перетворює поля на типізовані значення."""
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
                raise DataError(
                    "Некоректний заголовок CSV: очікуються стовпці "
                    "name, category, price, weight, minutes"
                )

            records: list[dict[str, object]] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row or any(row[field] is None for field in REQUIRED_FIELDS):
                    raise DataError(f"Рядок {row_number}: неповний або пошкоджений рядок CSV")

                name = str(row["name"]).strip()
                category = str(row["category"]).strip().upper()
                if not name:
                    raise DataError(f"Рядок {row_number}: поле name не може бути порожнім")
                if not category:
                    raise DataError(f"Рядок {row_number}: поле category не може бути порожнім")

                price = _parse_float(row["price"], "price", row_number)
                weight = _parse_int(row["weight"], "weight", row_number)
                minutes = _parse_int(row["minutes"], "minutes", row_number)

                records.append(
                    {
                        "name": name,
                        "category": category,
                        "price": price,
                        "weight": weight,
                        "minutes": minutes,
                    }
                )
            return records
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error


def _parse_float(raw_value: str, field_name: str, row_number: int) -> float:
    """Перетворює текстове поле на невід'ємне скінченне число з плаваючою точкою."""
    try:
        value = float(raw_value.strip())
    except (AttributeError, TypeError, ValueError) as error:
        raise DataError(f"Рядок {row_number}: поле {field_name} має бути числом") from error
    if not math.isfinite(value) or value < 0:
        raise DataError(
            f"Рядок {row_number}: поле {field_name} має бути невід'ємним скінченним числом"
        )
    return value


def _parse_int(raw_value: str, field_name: str, row_number: int) -> int:
    """Перетворює текстове поле на невід'ємне ціле число."""
    try:
        value = int(raw_value.strip())
    except (AttributeError, TypeError, ValueError) as error:
        raise DataError(f"Рядок {row_number}: поле {field_name} має бути цілим числом") from error
    if value < 0:
        raise DataError(f"Рядок {row_number}: поле {field_name} не може бути від'ємним")
    return value
