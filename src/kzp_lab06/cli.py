"""Інтерфейс командного рядка для генерації звіту по меню кафе."""

import argparse
import sys
from pathlib import Path

from .analysis import summarize_menu
from .errors import DataError
from .loader import load_records
from .reporting import format_report, write_report


def _print_data_error(error: DataError) -> None:
    """Виводить повідомлення про помилку вхідних даних у stderr у кодуванні UTF-8."""
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print(f"Помилка даних: {error}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    """Зчитує аргументи CLI, виконує аналіз меню та записує текстовий звіт."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06",
        description="Аналіз меню кафе з CSV-файлу та генерація текстового звіту.",
    )
    parser.add_argument("input_csv", type=Path, help="Шлях до вхідного CSV-файлу")
    parser.add_argument("output_report", type=Path, help="Шлях до вихідного файлу звіту")
    parser.add_argument(
        "--max-minutes",
        type=int,
        default=20,
        help="Максимальний час приготування для швидких страв (за замовчуванням 20)",
    )
    args = parser.parse_args(argv)

    try:
        records = load_records(args.input_csv)
        summary = summarize_menu(
            records,
            "price",
            "weight",
            max_minutes=args.max_minutes,
            price="Сумарна вартість швидких страв",
            weight="Сумарна вага швидких страв",
        )
        write_report(args.output_report, format_report(summary))
    except DataError as error:
        _print_data_error(error)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
