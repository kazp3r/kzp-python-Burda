"""Інтерфейс командного рядка для об'єктної обробки меню кафе."""

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from .analysis import summarize_menu
from .errors import DataError
from .loader import load_menu
from .reporting import format_report, write_report


def build_parser() -> argparse.ArgumentParser:
    """Створює парсер аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab07",
        description="Об'єктно-орієнтований аналіз меню кафе (ЛР № 7, Варіант 5).",
    )
    parser.add_argument("input_csv", type=Path, help="Шлях до вхідного CSV-файлу меню.")
    parser.add_argument("output_report", type=Path, help="Шлях до вихідного текстового звіту.")
    parser.add_argument(
        "--max-minutes",
        type=int,
        default=20,
        help="Поріг часу для швидких позицій у хвилинах (типово: 20).",
    )
    return parser


def run_cli(input_path: Path, output_path: Path, max_minutes: int = 20) -> int:
    """Виконує повний цикл завантаження, аналізу та збереження звіту."""
    if max_minutes < 0:
        raise DataError("Поріг часу --max-minutes не може бути від'ємним")

    items = load_menu(input_path)
    summary = summarize_menu(items, max_minutes=max_minutes)
    report_text = format_report(summary, max_minutes=max_minutes)
    write_report(output_path, report_text)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Точка входу CLI з обробкою винятків та поверненням коду завершення."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run_cli(args.input_csv, args.output_report, max_minutes=args.max_minutes)
    except (DataError, OSError) as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
