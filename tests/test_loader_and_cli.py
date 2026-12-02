"""Тести завантаження CSV у об'єкти, власного контекстного менеджера та CLI."""

from pathlib import Path

import pytest

from kzp_lab07.cli import main
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_menu
from kzp_lab07.models import Dish, Drink
from kzp_lab07.reporting import ReportFileWriter

EXPECTED_REPORT = (
    "Звіт по меню кафе (Варіант 5)\n"
    "Записів у меню: 6\n"
    "Категорії (3): DESSERT, DISH, DRINK\n"
    "Швидкі позиції (<= 20 хв): 5\n"
    "- Борщ український, з пампушками [DISH]: 115.00 грн, 20 хв\n"
    "- Капучино [DRINK]: 55.00 грн, 5 хв\n"
    "- Лимонад домашній [DRINK]: 65.00 грн, 4 хв\n"
    "- Сирник львівський [DESSERT]: 85.00 грн, 10 хв\n"
    "- Вареники з вишнями [DISH]: 95.00 грн, 15 хв\n"
    "Середня ціна за категоріями:\n"
    "- DESSERT: 85.00 грн\n"
    "- DISH: 150.00 грн\n"
    "- DRINK: 60.00 грн\n"
    "Найдешевша страва: Капучино (55.00 грн)\n"
    "Найдорожча страва: Качка запечена з яблуками (240.00 грн)\n"
)


def test_load_menu_creates_dish_and_drink_instances() -> None:
    """Перевіряє створення екземплярів Dish та Drink із контрольного CSV."""
    items = load_menu(Path("data/input.csv"))
    assert len(items) == 6
    assert isinstance(items[0], Dish)
    assert isinstance(items[1], Drink)
    assert any(isinstance(item, Dish) for item in items)
    assert any(isinstance(item, Drink) for item in items)


def test_load_menu_empty_table_and_corrupted_row(tmp_path: Path) -> None:
    """Перевіряє порожню таблицю із заголовком та виняток DataError із номером рядка."""
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("name,category,price,weight,minutes\n", encoding="utf-8")
    assert load_menu(empty_csv) == []

    broken_csv = tmp_path / "broken.csv"
    broken_csv.write_text(
        "name,category,price,weight,minutes\n"
        "Капучино,DRINK,55,250,5\n"
        "Помилкова страва,DISH,-10,200,15\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError) as exc_info:
        load_menu(broken_csv)
    assert "рядку 3" in str(exc_info.value)
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_custom_context_manager_closes_on_exception(tmp_path: Path) -> None:
    """Перевіряє закриття ReportFileWriter навіть при виникненні винятку всередині with."""
    target = tmp_path / "nested" / "report.txt"
    writer = ReportFileWriter(target)

    with pytest.raises(RuntimeError), writer:
        writer.write("Частковий запис\n")
        assert writer.closed is False
        raise RuntimeError("Імітація збою під час формування звіту")

    assert writer.closed is True
    assert target.exists()


def test_cli_success_equivalence_and_failure(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Перевіряє еквівалентність звіту ЛР № 6, код 0 при успіху та код 2 при помилці."""
    out_report = tmp_path / "summary.txt"
    exit_code = main(["data/input.csv", str(out_report)])

    assert exit_code == 0
    assert out_report.read_text(encoding="utf-8") == EXPECTED_REPORT

    err_code = main([str(tmp_path / "missing.csv"), str(tmp_path / "err.txt")])
    captured = capsys.readouterr()
    assert err_code == 2
    assert "Помилка:" in captured.err
