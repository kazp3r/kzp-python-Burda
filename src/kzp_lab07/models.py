"""Об'єктна модель меню кафе: базовий клас, підтипи, протокол та підсумок."""

from dataclasses import dataclass
from typing import Protocol


class MenuItemProtocol(Protocol):
    """Протокол позиції меню з властивостями та поліморфною оцінкою приготування."""

    @property
    def name(self) -> str:
        """Повертає назву позиції меню."""

    @property
    def category(self) -> str:
        """Повертає категорію позиції меню."""

    @property
    def price(self) -> float:
        """Повертає ціну позиції у гривнях."""

    @property
    def weight(self) -> int:
        """Повертає масу порції (г) або об'єм напою (мл)."""

    @property
    def minutes(self) -> int:
        """Повертає час приготування у хвилинах."""

    def preparation_score(self) -> float:
        """Обчислює індекс складності та тривалості приготування."""


class MenuItem:
    """Базова позиція меню кафе з інкапсульованим і перевіреним станом."""

    def __init__(
        self,
        name: str,
        category: str,
        price: float,
        weight: int,
        minutes: int,
    ) -> None:
        """Створює позицію меню та перевіряє інваріанти через властивості."""
        self.name = name
        self.category = category
        self.price = price
        self.weight = weight
        self.minutes = minutes

    @property
    def name(self) -> str:
        """Повертає назву позиції."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Встановлює непорожню назву позиції."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Назва позиції меню не може бути порожньою")
        self._name = cleaned

    @property
    def category(self) -> str:
        """Повертає нормалізовану категорію позиції."""
        return self._category

    @category.setter
    def category(self, value: str) -> None:
        """Встановлює непорожню категорію позиції у верхньому регістрі."""
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("Категорія позиції меню не може бути порожньою")
        self._category = cleaned

    @property
    def price(self) -> float:
        """Повертає ціну позиції."""
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        """Встановлює невід'ємну ціну позиції."""
        if value < 0:
            raise ValueError("Ціна не може бути від'ємною")
        self._price = float(value)

    @property
    def weight(self) -> int:
        """Повертає масу або об'єм позиції."""
        return self._weight

    @weight.setter
    def weight(self, value: int) -> None:
        """Встановлює додатну масу (г) або об'єм (мл)."""
        if value <= 0:
            raise ValueError("Вага або об'єм мають бути додатними")
        self._weight = int(value)

    @property
    def minutes(self) -> int:
        """Повертає час приготування у хвилинах."""
        return self._minutes

    @minutes.setter
    def minutes(self, value: int) -> None:
        """Встановлює невід'ємний час приготування."""
        if value < 0:
            raise ValueError("Час приготування не може бути від'ємним")
        self._minutes = int(value)

    def preparation_score(self) -> float:
        """Оголошує поліморфну операцію оцінки приготування для підтипів."""
        raise NotImplementedError("Підтипи повинні реалізувати метод preparation_score()")

    def __str__(self) -> str:
        """Повертає стисле людиночитне подання позиції меню."""
        return (
            f"{self.name} ({self.category}): "
            f"{self.price:.2f} грн, {self.weight} г/мл, {self.minutes} хв"
        )

    def __repr__(self) -> str:
        """Повертає діагностичне подання екземпляра з іменем конкретного класу."""
        return (
            f"{type(self).__name__}("
            f"name={self.name!r}, "
            f"category={self.category!r}, "
            f"price={self.price!r}, "
            f"weight={self.weight!r}, "
            f"minutes={self.minutes!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює позиції одного конкретного підтипу за повним станом."""
        if not isinstance(other, MenuItem):
            return NotImplemented
        return type(self) is type(other) and (
            self.name,
            self.category,
            self.price,
            self.weight,
            self.minutes,
        ) == (
            other.name,
            other.category,
            other.price,
            other.weight,
            other.minutes,
        )

    def __lt__(self, other: object) -> bool:
        """Забезпечує природне впорядкування позицій за ціною, а далі за назвою."""
        if not isinstance(other, MenuItem):
            return NotImplemented
        return (self.price, self.name) < (other.price, other.name)


class Dish(MenuItem):
    """Описує страву або десерт з урахуванням маси порції та часу приготування."""

    def __init__(
        self,
        name: str,
        category: str,
        price: float,
        weight: int,
        minutes: int,
    ) -> None:
        """Ініціалізує страву через конструктор базового класу."""
        super().__init__(name, category, price, weight, minutes)

    def preparation_score(self) -> float:
        """Обчислює індекс приготування страви за часом та масою порції."""
        return round(self.minutes * 2.0 + self.weight / 100.0, 2)


class Drink(MenuItem):
    """Описує напій з урахуванням об'єму (мл) та часу приготування."""

    def __init__(
        self,
        name: str,
        category: str,
        price: float,
        weight: int,
        minutes: int,
    ) -> None:
        """Ініціалізує напій через конструктор базового класу."""
        super().__init__(name, category, price, weight, minutes)

    def preparation_score(self) -> float:
        """Обчислює індекс приготування напою за часом та об'ємом."""
        return round(self.minutes * 1.5 + self.weight / 250.0, 2)


@dataclass(frozen=True)
class MenuSummary:
    """Зберігає незмінний підсумок об'єктного аналізу меню кафе."""

    total_items: int
    categories: tuple[str, ...]
    quick_items: tuple[str, ...]
    average_price_by_category: tuple[tuple[str, float], ...]
    cheapest_item: MenuItem | None
    most_expensive_item: MenuItem | None
    average_preparation_score: float
