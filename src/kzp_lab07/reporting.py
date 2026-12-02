"""Форматування та безпечний запис текстового звіту через власний контекстний менеджер."""

from pathlib import Path
from types import TracebackType
from typing import TextIO

from .models import MenuSummary


class ReportFileWriter:
    """Власний контекстний менеджер для безпечного запису звіту у файл UTF-8."""

    def __init__(self, path: Path) -> None:
        """Зберігає цільовий шлях до файлу звіту."""
        self.path = path
        self._handle: TextIO | None = None
        self.closed = False

    def __enter__(self) -> "ReportFileWriter":
        """Створює батьківські каталоги та відкриває файл звіту для запису."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._handle = self.path.open("w", encoding="utf-8", newline="\n")
        self.closed = False
        return self

    def write(self, content: str) -> None:
        """Записує текстовий вміст у відкритий файл звіту."""
        if self._handle is None or self.closed:
            raise RuntimeError("Файл звіту не відкритий для запису")
        self._handle.write(content)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool:
        """Гарантовано закриває файловий дескриптор навіть у разі винятку."""
        if self._handle is not None and not self._handle.closed:
            self._handle.close()
        self.closed = True
        return False


def format_report(summary: MenuSummary, max_minutes: int = 20) -> str:
    """Формує текстовий звіт у форматі, сумісному з попередньою роботою."""
    categories_text = ", ".join(summary.categories) if summary.categories else "немає"
    lines = [
        "Звіт по меню кафе (Варіант 5)",
        f"Записів у меню: {summary.total_items}",
        f"Категорії ({len(summary.categories)}): {categories_text}",
        f"Швидкі позиції (<= {max_minutes} хв): {len(summary.quick_items)}",
    ]

    if summary.quick_items:
        lines.extend(f"- {entry}" for entry in summary.quick_items)
    else:
        lines.append("- немає")

    lines.append("Середня ціна за категоріями:")
    if summary.average_price_by_category:
        lines.extend(
            f"- {category}: {avg_price:.2f} грн"
            for category, avg_price in summary.average_price_by_category
        )
    else:
        lines.append("- немає")

    if summary.cheapest_item is not None:
        lines.append(
            f"Найдешевша страва: {summary.cheapest_item.name} "
            f"({summary.cheapest_item.price:.2f} грн)"
        )
    else:
        lines.append("Найдешевша страва: немає")

    if summary.most_expensive_item is not None:
        lines.append(
            f"Найдорожча страва: {summary.most_expensive_item.name} "
            f"({summary.most_expensive_item.price:.2f} грн)"
        )
    else:
        lines.append("Найдорожча страва: немає")

    return "\n".join(lines) + "\n"


def write_report(output_path: Path, report_text: str) -> None:
    """Записує сформований звіт у файл за допомогою ReportFileWriter."""
    with ReportFileWriter(output_path) as writer:
        writer.write(report_text)
