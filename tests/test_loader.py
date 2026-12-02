"""Тести модуля завантаження та валідації CSV-даних меню кафе."""

from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records


def test_load_records_parses_valid_csv_and_quoted_comma(tmp_path: Path) -> None:
    """Перевіряє читання коректних записів, перетворення типів і текстове поле з комою."""
    csv_file = tmp_path / "menu.csv"
    csv_file.write_text(
        "name,category,price,weight,minutes\n"
        '"Борщ український, з пампушками",dish,115.5,380,20\n'
        "Капучино,DRINK,55.0,250,5\n",
        encoding="utf-8",
    )

    records = load_records(csv_file)

    assert len(records) == 2
    assert records[0] == {
        "name": "Борщ український, з пампушками",
        "category": "DISH",
        "price": 115.5,
        "weight": 380,
        "minutes": 20,
    }
    assert isinstance(records[0]["price"], float)
    assert isinstance(records[0]["weight"], int)
    assert isinstance(records[0]["minutes"], int)


def test_load_records_empty_table_returns_empty_list(tmp_path: Path) -> None:
    """Перевіряє повернення порожнього списку для CSV лише із заголовком."""
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("name,category,price,weight,minutes\n", encoding="utf-8")

    assert load_records(csv_file) == []


def test_load_records_rejects_missing_column_or_empty_file(tmp_path: Path) -> None:
    """Перевіряє помилку DataError при відсутньому стовпці або порожньому файлі."""
    missing_col = tmp_path / "missing_col.csv"
    missing_col.write_text("name,category,price,weight\nЧай,DRINK,40,250\n", encoding="utf-8")

    empty_file = tmp_path / "blank.csv"
    empty_file.write_text("", encoding="utf-8")

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(missing_col)

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_records(empty_file)


def test_load_records_invalid_number_reports_row_and_preserves_cause(tmp_path: Path) -> None:
    """Перевіряє номер рядка та збереження першопричини при хибному числі."""
    csv_file = tmp_path / "bad_price.csv"
    csv_file.write_text(
        "name,category,price,weight,minutes\n"
        "Капучино,DRINK,55.0,250,5\n"
        "Сирник,DESSERT,не_число,180,10\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 3: поле price має бути числом") as exc_info:
        load_records(csv_file)

    assert isinstance(exc_info.value.__cause__, ValueError)


def test_load_records_rejects_negative_or_empty_values(tmp_path: Path) -> None:
    """Перевіряє відхилення від'ємних чисел, порожніх полів і неповних рядків."""
    neg_file = tmp_path / "negative.csv"
    neg_file.write_text(
        "name,category,price,weight,minutes\nЛимонад,DRINK,-10.0,300,4\n",
        encoding="utf-8",
    )

    empty_name = tmp_path / "empty_name.csv"
    empty_name.write_text(
        "name,category,price,weight,minutes\n   ,DRINK,50.0,250,5\n",
        encoding="utf-8",
    )

    truncated = tmp_path / "truncated.csv"
    truncated.write_text(
        "name,category,price,weight,minutes\nКапучино,DRINK,55.0\n",
        encoding="utf-8",
    )

    with pytest.raises(
        DataError, match="Рядок 2: поле price має бути невід'ємним скінченним числом"
    ):
        load_records(neg_file)

    with pytest.raises(DataError, match="Рядок 2: поле name не може бути порожнім"):
        load_records(empty_name)

    with pytest.raises(DataError, match="Рядок 2: неповний або пошкоджений рядок CSV"):
        load_records(truncated)


def test_load_records_missing_file_wraps_os_error(tmp_path: Path) -> None:
    """Перевіряє обгортання системної помилки читання файлу у DataError."""
    missing = tmp_path / "does_not_exist.csv"

    with pytest.raises(DataError, match="Не вдалося прочитати файл") as exc_info:
        load_records(missing)

    assert isinstance(exc_info.value.__cause__, OSError)
