# Кросплатформні засоби програмування — Проєкт «Меню кафе» (Лабораторна робота № 6)

**Виконав:** ст. гр. КІ-304 Бурда О. В. | **Варіант:** 5 (Меню кафе)

Модульний Python-пакет `kzp_lab06` для зчитування CSV-даних меню кафе у кодуванні UTF-8, перетворення та валідації полів, аналізу за списками, множинами й словниками та генерації детермінованого текстового звіту.

## Структура проєкту

- `pyproject.toml` — метадані пакета `kzp-lab06`, точка входу CLI, залежності `pytest`, `ruff`, `build` та правила форматування/лінтингу.
- `src/kzp_lab06/errors.py` — власний виняток `DataError(ValueError)` для помилок формату й валідації.
- `src/kzp_lab06/loader.py` — читання CSV через `csv.DictReader` (`encoding="utf-8"`, `newline=""`), перевірка заголовка й перетворення числових полів із номером рядка у повідомленні.
- `src/kzp_lab06/analysis.py` — відбір швидких страв (`minutes <= 20`), пошук унікальних категорій (`set`), обчислення середньої ціни за категоріями (`dict`), пошук найдешевшої й найдорожчої позицій та узагальнююча функція `summarize_menu` з типовим параметром, `*args` і `**kwargs`.
- `src/kzp_lab06/reporting.py` — детерміноване форматування та запис звіту у UTF-8 через `with Path.open(...)`.
- `src/kzp_lab06/cli.py` — інтерфейс командного рядка (`kzp-lab06` / `python -m kzp_lab06.cli`) із кодом завершення `0` при успіху та `2` при `DataError`.
- `tests/` — модульні та інтеграційні тести `pytest` (`test_loader.py`, `test_analysis_and_cli.py`).
- `data/input.csv` — контрольний набір даних варіанта 5 (6 записів, дублікати категорій, граничне значення `minutes=20`, назва з комою в лапках).

## Швидкий старт і перевірка

```powershell
# 1. Створення віртуального середовища та встановлення залежностей
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"

# 2. Запуск тестів та перевірок якості коду
.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\ruff.exe check
.venv\Scripts\ruff.exe format --check

# 3. Запуск CLI для побудови звіту
.venv\Scripts\python.exe -m kzp_lab06.cli data/input.csv reports/summary.txt

# 4. Збірка wheel-пакета
.venv\Scripts\python.exe -m build
```
