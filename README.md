# kzp-lab07 — Об'єктно-орієнтована обробка даних меню кафе (Варіант 5)

Пакет `kzp_lab07` (версія `0.2.0`) реалізує об'єктно-орієнтовану модель предметної області **«Меню кафе»** у межах лабораторної роботи № 7 з дисципліни «Кросплатформне програмування». Проєкт переводить обробку табличних даних зі словникової моделі (ЛР № 6) на типізовану ієрархію класів із перевіркою інваріантів, поліморфізмом через `typing.Protocol`, незмінним підсумком `@dataclass(frozen=True)` та безпечним записом звіту через власний контекстний менеджер.

## Структура репозиторію

```text
kzp-python-Burda/
├── .github/workflows/python-checks.yml  # CI: pytest, ruff, build wheel (Linux/Windows/macOS)
├── data/input.csv                       # Контрольний набір даних меню кафе (6 позицій)
├── reports/                             # Згенеровані текстові звіти
├── src/kzp_lab07/
│   ├── __init__.py                      # Публічний API пакета
│   ├── errors.py                        # Спеціалізований виняток DataError
│   ├── models.py                        # MenuItemProtocol, MenuItem, Dish, Drink, MenuSummary
│   ├── loader.py                        # Завантаження CSV та фабрика об'єктів build_menu_item()
│   ├── analysis.py                      # Поліморфна аналітика без перевірок isinstance
│   ├── reporting.py                     # Власний контекстний менеджер ReportFileWriter і форматування
│   └── cli.py                           # Інтерфейс командного рядка kzp-lab07
├── tests/
│   ├── test_models.py                   # Тести @property, підтипів, спеціальних методів і Protocol
│   └── test_loader_and_cli.py           # Тести CSV-завантаження, ReportFileWriter і CLI
├── pyproject.toml                       # Конфігурація пакета, точки входу CLI, pytest і ruff
├── README.md                            # Інструкція зі встановлення та запуску
└── REPORT.md                            # Повний звіт про виконання лабораторної роботи № 7
```

## Встановлення та запуск

1. **Створення й активація віртуального середовища (Windows PowerShell):**
   ```powershell
   python -m venv .venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
   .\.venv\Scripts\Activate.ps1
   ```

2. **Встановлення пакета в режимі розробки з інструментами тестування та лінтингу:**
   ```powershell
   pip install -e ".[dev]"
   ```

3. **Запуск CLI-утиліти:**
   ```powershell
   kzp-lab07 data/input.csv reports/summary.txt
   ```
   Або через модуль Python із додатковим порогом часу швидких позицій:
   ```powershell
   python -m kzp_lab07.cli data/input.csv reports/summary.txt --max-minutes 15
   ```

## Перевірка якості коду та збірка пакета

```powershell
pytest -v
ruff check src tests
ruff format --check src tests
python -m build --wheel
```

## Приклад згенерованого звіту

```text
Звіт по меню кафе (Варіант 5)
Записів у меню: 6
Категорії (3): DESSERT, DISH, DRINK
Швидкі позиції (<= 20 хв): 5
- Борщ український, з пампушками [DISH]: 115.00 грн, 20 хв
- Капучино [DRINK]: 55.00 грн, 5 хв
- Лимонад домашній [DRINK]: 65.00 грн, 4 хв
- Сирник львівський [DESSERT]: 85.00 грн, 10 хв
- Вареники з вишнями [DISH]: 95.00 грн, 15 хв
Середня ціна за категоріями:
- DESSERT: 85.00 грн
- DISH: 150.00 грн
- DRINK: 60.00 грн
Найдешевша страва: Капучино (55.00 грн)
Найдорожча страва: Качка запечена з яблуками (240.00 грн)
```