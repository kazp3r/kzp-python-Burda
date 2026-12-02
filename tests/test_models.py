"""Поведінкові тести для MenuItem, @property, підтипів, протоколу та MenuSummary."""

from dataclasses import FrozenInstanceError

import pytest

from kzp_lab07.analysis import (
    average_preparation_score,
    filter_quick_items,
    highest_preparation_score_item,
    summarize_menu,
)
from kzp_lab07.models import Dish, Drink, MenuSummary


def test_property_validation_valid_zero_and_invalid() -> None:
    """Перевіряє коректні, нульові, граничні та помилкові значення у setter."""
    dish = Dish("  Борщ  ", " dish ", 115.0, 350, 20)
    assert dish.name == "Борщ"
    assert dish.category == "DISH"

    dish.price = 0.0
    dish.minutes = 0
    dish.weight = 1
    assert dish.price == 0.0
    assert dish.minutes == 0
    assert dish.weight == 1

    with pytest.raises(ValueError):
        dish.name = "   "
    with pytest.raises(ValueError):
        dish.category = ""
    with pytest.raises(ValueError):
        dish.price = -0.01
    with pytest.raises(ValueError):
        dish.weight = 0
    with pytest.raises(ValueError):
        dish.minutes = -1


def test_subtypes_have_different_preparation_scores() -> None:
    """Перевіряє поліморфне обчислення preparation_score у Dish та Drink."""
    dish = Dish("Сирник", "DESSERT", 85.0, 200, 10)
    drink = Drink("Лимонад", "DRINK", 65.0, 250, 10)

    assert dish.preparation_score() == 22.0
    assert drink.preparation_score() == 16.0
    assert dish.preparation_score() != drink.preparation_score()


def test_special_methods_str_repr_eq_and_ordering() -> None:
    """Перевіряє __str__, __repr__, __eq__ (дублікати й різні типи) та сортування."""
    first = Drink("Капучино", "DRINK", 55.0, 250, 5)
    duplicate = Drink("Капучино", "drink", 55.0, 250, 5)
    different_subtype = Dish("Капучино", "DRINK", 55.0, 250, 5)
    expensive = Dish("Качка", "DISH", 240.0, 320, 35)

    assert first == duplicate
    assert first != different_subtype
    assert (first == "Капучино") is False
    assert str(first) == "Капучино (DRINK): 55.00 грн, 250 г/мл, 5 хв"
    assert repr(first) == (
        "Drink(name='Капучино', category='DRINK', price=55.0, weight=250, minutes=5)"
    )
    assert sorted([expensive, first]) == [first, expensive]


def test_summary_dataclass_is_frozen() -> None:
    """Перевіряє незмінність та порівняння @dataclass(frozen=True) MenuSummary."""
    summary_a = MenuSummary(
        total_items=2,
        categories=("DISH", "DRINK"),
        quick_items=("Капучино [DRINK]: 55.00 грн, 5 хв",),
        average_price_by_category=(("DISH", 115.0), ("DRINK", 55.0)),
        cheapest_item=None,
        most_expensive_item=None,
        average_preparation_score=26.0,
    )
    summary_b = MenuSummary(
        total_items=2,
        categories=("DISH", "DRINK"),
        quick_items=("Капучино [DRINK]: 55.00 грн, 5 хв",),
        average_price_by_category=(("DISH", 115.0), ("DRINK", 55.0)),
        cheapest_item=None,
        most_expensive_item=None,
        average_preparation_score=26.0,
    )

    assert summary_a == summary_b
    with pytest.raises(FrozenInstanceError):
        summary_a.total_items = 10  # type: ignore[misc]


def test_protocol_duck_typing_without_inheritance() -> None:
    """Перевіряє роботу функцій analysis зі стороннім об'єктом за контрактом Protocol."""

    class CustomCombo:
        name = "Бізнес-ланч"
        category = "COMBO"
        price = 140.0
        weight = 500
        minutes = 12

        def preparation_score(self) -> float:
            return 30.5

    items = [Drink("Еспресо", "DRINK", 45.0, 50, 2), CustomCombo()]
    quick = filter_quick_items(items, max_minutes=15)
    best = highest_preparation_score_item(items)

    assert len(quick) == 2
    assert best is not None
    assert best.name == "Бізнес-ланч"
    assert average_preparation_score(items) == 16.85


def test_empty_input_summary() -> None:
    """Перевіряє формування підсумку для порожнього списку об'єктів."""
    summary = summarize_menu([])
    assert summary.total_items == 0
    assert summary.categories == ()
    assert summary.quick_items == ()
    assert summary.cheapest_item is None
    assert summary.most_expensive_item is None
    assert summary.average_preparation_score == 0.0
