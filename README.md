# Python Basic

Домашние задания курса Python Basic. Каждое задание лежит в отдельной папке.

## Требования

- Python 3.10+
- `basics` – только стандартная библиотека, зависимости не нужны.
- `final_project` – зависимости из `final_project/requirements.txt` (без `pandas` и `numpy`).

## Запуск

### Финальный проект (Нобелевские лауреаты)

```bash
cd final_project
pip install -r requirements.txt
pytest -v
flake8 .
```

Ноутбук `final_project/laureates_countries_task.ipynb` запускается из папки `final_project/`.

## Проверка стиля

```bash
pip install flake8
flake8 final_project
```

## Задания

| Папка | Тема |
|---|---|
| `basics` | Основы языка |
| `final_project` | Финальный DS-проект: анализ Нобелевских лауреатов |
