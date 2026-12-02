"""Тести аналізу даних, форматування звіту та інтерфейсу CLI."""

from pathlib import Path

import pytest

from kzp_lab06.analysis import (
    average_price_by_category,
    cheapest_and_most_expensive,
    quick_menu_items,
    summarize_menu,
    unique_categories,
)
from kzp_lab06.cli import main
from kzp_lab06.reporting import format_report, write_report


def _sample_records() -> list[dict[str, object]]:
    return [
        {
            "name": "Борщ, з пампушками",
            "category": "DISH",
            "price": 115.0,
            "weight": 380,
            "minutes": 20,
        },
        {"name": "Капучино", "category": "DRINK", "price": 55.0, "weight": 250, "minutes": 5},
        {"name": "Лимонад", "category": "DRINK", "price": 65.0, "weight": 300, "minutes": 4},
        {
            "name": "Качка запечена",
            "category": "DISH",
            "price": 245.0,
            "weight": 450,
            "minutes": 45,
        },
    ]


def test_analysis_filtering_duplicates_and_extremes() -> None:
    """Перевіряє відбір minutes <= 20, множину категорій, середні ціни та екстремуми."""
    records = _sample_records()

    quick = quick_menu_items(records)
    assert [item["name"] for item in quick] == ["Борщ, з пампушками", "Капучино", "Лимонад"]
    assert quick_menu_items(records, max_minutes=2) == []

    assert unique_categories(records) == {"DISH", "DRINK"}
    assert average_price_by_category(records) == {"DISH": 180.0, "DRINK": 60.0}

    cheapest, most_expensive = cheapest_and_most_expensive(records)
    assert cheapest is not None and cheapest["name"] == "Капучино"
    assert most_expensive is not None and most_expensive["name"] == "Качка запечена"
    assert cheapest_and_most_expensive([]) == (None, None)


def test_summarize_menu_supports_defaults_args_and_kwargs() -> None:
    """Перевіряє типові параметри, *args, **kwargs і відхилення невідомої метрики."""
    records = _sample_records()

    summary = summarize_menu(
        records,
        "price",
        "weight",
        max_minutes=10,
        price="Сума швидких напоїв",
    )

    assert summary["total_count"] == 4
    assert summary["quick_count"] == 2
    assert summary["categories"] == ["DISH", "DRINK"]
    assert summary["Сума швидких напоїв"] == 120.0
    assert summary["weight"] == 550.0

    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize_menu(records, "calories")


def test_write_report_creates_utf8_file(tmp_path: Path) -> None:
    """Перевіряє форматування порожнього звіту та запис файлу UTF-8 через with."""
    empty_summary = summarize_menu([])
    text = format_report(empty_summary)
    assert "Записів у меню: 0" in text
    assert "Найдешевша страва: немає даних" in text

    out_path = tmp_path / "nested" / "summary.txt"
    write_report(out_path, text)
    assert out_path.read_text(encoding="utf-8") == text


def test_cli_returns_zero_on_success_and_nonzero_on_data_error(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Перевіряє коди завершення CLI для коректного та пошкодженого CSV."""
    valid_csv = tmp_path / "input.csv"
    valid_csv.write_text(
        "name,category,price,weight,minutes\n"
        "Капучино,DRINK,55.0,250,5\n"
        "Сирник,DESSERT,85.0,180,10\n",
        encoding="utf-8",
    )
    report_file = tmp_path / "out" / "report.txt"

    exit_ok = main([str(valid_csv), str(report_file)])
    assert exit_ok == 0
    content = report_file.read_text(encoding="utf-8")
    assert "Записів у меню: 2" in content
    assert "Найдешевша страва: Капучино (55.00 грн)" in content

    broken_csv = tmp_path / "broken.csv"
    broken_csv.write_text(
        "name,category,price,weight,minutes\nКапучино,DRINK,oops,250,5\n",
        encoding="utf-8",
    )
    exit_err = main([str(broken_csv), str(report_file)])
    captured = capsys.readouterr()
    assert exit_err == 2
    assert "Помилка даних: Рядок 2: поле price має бути числом" in captured.err
