"""Универсальные функции фильтрации, группировки и агрегации датасетов."""

from collections import defaultdict
from collections.abc import Callable, Sequence
from typing import Any

Record = dict[str, Any]
ConditionValue = Any | Callable[[Any], bool]
Aggregator = Callable[[list[Record]], Any]


def _matches_conditions(
    record: Record,
    conditions: dict[str, ConditionValue],
) -> bool:
    """Проверяет, удовлетворяет ли одна запись всем условиям фильтра."""
    for field, expected in conditions.items():
        actual = record.get(field)
        if callable(expected):
            if not expected(actual):
                return False
        elif actual != expected:
            return False
    return True


def filter_by_conditions(
    data: Sequence[Record],
    conditions: dict[str, ConditionValue],
) -> list[Record]:
    """Фильтрует список словарей по условиям (аналог SQL WHERE).

    Значением условия может быть конкретное значение (сравнение через ``==``)
    или функция-предикат, принимающая значение поля и возвращающая bool.
    """
    return [
        record
        for record in data
        if _matches_conditions(record, conditions)
    ]


def filter_by_predicate(
    data: Sequence[Record],
    predicate: Callable[[Record], bool],
) -> list[Record]:
    """Фильтрует список словарей произвольной функцией над всей записью."""
    return [record for record in data if predicate(record)]


def group_by_attributes(
    data: Sequence[Record],
    attributes: Sequence[str],
    drop_missing: bool = False,
) -> dict[tuple[Any, ...], list[Record]]:
    """Группирует список словарей по кортежу значений указанных атрибутов.

    При ``drop_missing=True`` записи, у которых хотя бы один атрибут
    группировки равен None, исключаются из результата.
    """
    if not attributes:
        raise ValueError('Список attributes не должен быть пустым.')

    grouped: dict[tuple[Any, ...], list[Record]] = defaultdict(list)
    for record in data:
        key = tuple(record.get(attr) for attr in attributes)
        if drop_missing and any(value is None for value in key):
            continue
        grouped[key].append(record)
    return dict(grouped)


def apply_aggregations(
    records: list[Record],
    aggregations: Aggregator | dict[str, Aggregator],
) -> Any:
    """Применяет одну функцию агрегации или словарь агрегаций к списку."""
    if callable(aggregations):
        return aggregations(records)
    return {
        name: func(records)
        for name, func in aggregations.items()
    }


def aggregate_groups(
    grouped_data: dict[Any, list[Record]],
    aggregations: Aggregator | dict[str, Aggregator],
) -> dict[Any, Any]:
    """Применяет агрегацию или набор агрегаций к каждой группе словаря."""
    return {
        group_key: apply_aggregations(records, aggregations)
        for group_key, records in grouped_data.items()
    }


def explode_attribute(
    data: Sequence[Record],
    list_attr: str,
    prefix: str = '',
) -> list[Record]:
    """Разворачивает поле со списком словарей в плоские строки (explode).

    Полезно для перехода от уровня лауреата к уровню отдельной премии.
    """
    exploded: list[Record] = []
    for record in data:
        nested_items = record.get(list_attr)
        if not nested_items:
            continue
        base = {
            key: value
            for key, value in record.items()
            if key != list_attr
        }
        for item in nested_items:
            if prefix:
                nested_fields = {f'{prefix}{k}': v for k, v in item.items()}
                exploded.append({**base, **nested_fields})
            else:
                exploded.append({**base, **item})
    return exploded
