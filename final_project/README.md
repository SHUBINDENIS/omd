# Финальный проект – анализ Нобелевских лауреатов

Парсинг и разведочный анализ датасета Нобелевских лауреатов (API v2.1
`nobelprize.org`) без использования `pandas` и `numpy` – на стандартной
библиотеке Python (`statistics`, `collections`, `math`, `re`), `requests`
и `matplotlib`.

## Требования

- Python 3.10+
- Зависимости из `requirements.txt` (`requests`, `matplotlib`, `pytest`, `flake8`)

## Установка

```bash
cd final_project
pip install -r requirements.txt
```

## Тесты и проверка кода

```bash
cd final_project
pytest -v
flake8 .
mypy .
```

## Запуск ноутбука

Запускайте `laureates_countries_task.ipynb` из директории `final_project/`
(чтобы локальные модули импортировались напрямую):

```bash
cd final_project
jupyter notebook laureates_countries_task.ipynb
```

По умолчанию ноутбук загружает живые данные с
`https://api.nobelprize.org/2.1/laureates?limit=1200`. Если сетевой доступ к
API ограничен (например, Cloudflare WAF для текущего IP), сохраните JSON-ответ
этого URL из браузера в файл `final_project/laureates_cache.json` – ноутбук
автоматически подхватит локальный кэш.

## Структура

| Файл | Назначение |
|---|---|
| `json_dict_processing.py` | Извлечение вложенных полей и обработка словарей по конфигу |
| `prizes_configs.py` | Конфиг `CONFIG_PRIZE` (с полем `motivation`) и `prize_processor` |
| `laureates_configs.py` | `process_year`, `CONFIG_PERSON`, `CONFIG_ORG` и процессоры лауреатов |
| `dataset_helpers.py` | Фильтрация, группировка, агрегация групп и `explode_attribute` |
| `aggregations.py` | Среднее, медиана, min/max, count, пропуски и топ-N на `statistics` |
| `atribute_manager.py` | Интерфейс добавления, обновления, переименования и удаления полей |
| `stopwords.py` | Конфиг стоп-слов, очистка текстов мотиваций и расчёт TF-IDF |
| `test_*.py` | Юнит-тесты рядом с каждым модулем (47 тестов) |
| `laureates_countries_task.ipynb` | EDA, 4 тематических анализа с графиками и бонус по мотивациям |
