"""Функции расчёта базовых статистик и рейтингов без pandas и numpy."""

from collections.abc import Callable, Mapping, Sequence
import statistics
from typing import Any, TypeGuard

Record = dict[str, Any]


def _is_number(value: Any) -> TypeGuard[int | float]:
    """Проверяет, что значение – int или float (исключая bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def extract_numeric_values(
    records: Sequence[Record],
    field: str,
) -> list[int | float]:
    """Возвращает список числовых значений поля (исключая None и bool)."""
    return [
        value
        for record in records
        if _is_number(value := record.get(field))
    ]


def count_records(
    records: Sequence[Record],
    field: str | None = None,
) -> int:
    """Считает количество записей или непустых значений указанного поля."""
    if field is None:
        return len(records)
    return sum(1 for record in records if record.get(field) is not None)


def mean_value(records: Sequence[Record], field: str) -> float | None:
    """Вычисляет среднее арифметическое по полю через statistics.mean."""
    values = extract_numeric_values(records, field)
    if not values:
        return None
    return float(statistics.mean(values))


def median_value(records: Sequence[Record], field: str) -> float | None:
    """Вычисляет медиану по полю через statistics.median."""
    values = extract_numeric_values(records, field)
    if not values:
        return None
    return float(statistics.median(values))


def min_value(records: Sequence[Record], field: str) -> int | float | None:
    """Возвращает минимальное числовое значение поля или None."""
    values = extract_numeric_values(records, field)
    if not values:
        return None
    return min(values)


def max_value(records: Sequence[Record], field: str) -> int | float | None:
    """Возвращает максимальное числовое значение поля или None."""
    values = extract_numeric_values(records, field)
    if not values:
        return None
    return max(values)


def count_missing(
    records: Sequence[Record],
    fields: Sequence[str] | None = None,
) -> dict[str, int]:
    """Считает пропуски (отсутствующий ключ, None или пустая строка)."""
    if fields is None:
        target_fields: Sequence[str] = list(
            dict.fromkeys(key for record in records for key in record)
        )
    else:
        target_fields = fields

    return {
        field: sum(
            1
            for record in records
            if record.get(field) is None or record.get(field) == ''
        )
        for field in target_fields
    }


def missing_ratios(
    records: Sequence[Record],
    fields: Sequence[str] | None = None,
) -> dict[str, float]:
    """Возвращает долю пропусков (от 0 до 1) для каждого поля."""
    counts = count_missing(records, fields=fields)
    total = len(records)
    if total == 0:
        return {field: 0.0 for field in counts}
    return {
        field: count / total
        for field, count in counts.items()
    }


def top_n_by_value(
    mapping: Mapping[Any, int | float | None],
    n: int = 5,
    reverse: bool = True,
) -> list[tuple[Any, int | float]]:
    """Возвращает топ-N пар (ключ, значение) из словаря по числовой метрике."""
    if n < 0:
        raise ValueError('Параметр n не может быть отрицательным.')
    valid_items: list[tuple[Any, int | float]] = [
        (key, value)
        for key, value in mapping.items()
        if _is_number(value)
    ]
    if reverse:
        # При равных значениях сортируем ключи по алфавиту.
        ordered = sorted(
            valid_items,
            key=lambda item: (-item[1], str(item[0])),
        )
    else:
        ordered = sorted(
            valid_items,
            key=lambda item: (item[1], str(item[0])),
        )
    return ordered[:n]


def top_n_records(
    records: Sequence[Record],
    field: str,
    n: int = 5,
    reverse: bool = True,
) -> list[Record]:
    """Возвращает топ-N записей по числовому значению указанного поля."""
    if n < 0:
        raise ValueError('Параметр n не может быть отрицательным.')
    valid_records = [
        record
        for record in records
        if _is_number(record.get(field))
    ]
    ordered = sorted(
        valid_records,
        key=lambda record: record[field],
        reverse=reverse,
    )
    return ordered[:n]


def agg_count(field: str | None = None) -> Callable[[Sequence[Record]], int]:
    """Создаёт агрегатор подсчёта записей."""
    return lambda records: count_records(records, field=field)


def agg_mean(field: str) -> Callable[[Sequence[Record]], float | None]:
    """Создаёт агрегатор среднего значения по полю."""
    return lambda records: mean_value(records, field)


def agg_median(field: str) -> Callable[[Sequence[Record]], float | None]:
    """Создаёт агрегатор медианы по полю."""
    return lambda records: median_value(records, field)


def agg_min(field: str) -> Callable[[Sequence[Record]], int | float | None]:
    """Создаёт агрегатор минимума по полю."""
    return lambda records: min_value(records, field)


def agg_max(field: str) -> Callable[[Sequence[Record]], int | float | None]:
    """Создаёт агрегатор максимума по полю."""
    return lambda records: max_value(records, field)
