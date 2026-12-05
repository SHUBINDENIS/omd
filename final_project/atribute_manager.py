"""Переиспользуемый интерфейс добавления, обновления и удаления полей."""

from collections.abc import Callable, Sequence
from typing import Any

Record = dict[str, Any]
ValueProvider = Any | Callable[[Record], Any]


def _resolve_value(record: Record, value_or_func: ValueProvider) -> Any:
    if callable(value_or_func):
        return value_or_func(record)
    return value_or_func


def add_attribute(
    records: Sequence[Record],
    name: str,
    value_or_func: ValueProvider,
    overwrite: bool = False,
    inplace: bool = False,
) -> list[Record]:
    """Добавляет атрибут в каждую запись датасета.

    Если ``value_or_func`` является функцией, она вызывается для каждой записи.
    При ``overwrite=False`` и наличии ключа выбрасывает ValueError.
    """
    result: list[Record] = []
    for record in records:
        if not overwrite and name in record:
            raise ValueError(f'Атрибут {name!r} уже существует в записи.')
        target = record if inplace else dict(record)
        target[name] = _resolve_value(record, value_or_func)
        result.append(target)
    return result


def update_attribute(
    records: Sequence[Record],
    name: str,
    value_or_func: ValueProvider,
    create_if_missing: bool = True,
    inplace: bool = False,
) -> list[Record]:
    """Обновляет значение атрибута в записях датасета.

    При ``create_if_missing=False`` и отсутствии ключа выбрасывает KeyError.
    """
    result: list[Record] = []
    for record in records:
        if not create_if_missing and name not in record:
            raise KeyError(f'Атрибут {name!r} отсутствует в записи.')
        target = record if inplace else dict(record)
        target[name] = _resolve_value(record, value_or_func)
        result.append(target)
    return result


def remove_attribute(
    records: Sequence[Record],
    name: str,
    ignore_missing: bool = True,
    inplace: bool = False,
) -> list[Record]:
    """Удаляет атрибут из каждой записи датасета."""
    result: list[Record] = []
    for record in records:
        if not ignore_missing and name not in record:
            raise KeyError(f'Атрибут {name!r} отсутствует в записи.')
        target = record if inplace else dict(record)
        target.pop(name, None)
        result.append(target)
    return result


def rename_attribute(
    records: Sequence[Record],
    old_name: str,
    new_name: str,
    overwrite: bool = False,
    inplace: bool = False,
) -> list[Record]:
    """Переименовывает атрибут в записях, где он присутствует."""
    result: list[Record] = []
    for record in records:
        target = record if inplace else dict(record)
        if old_name in target:
            if not overwrite and new_name in target and new_name != old_name:
                raise ValueError(
                    f'Целевой атрибут {new_name!r} уже существует.'
                )
            target[new_name] = target.pop(old_name)
        result.append(target)
    return result


class AttributeManager:
    """Цепочечный менеджер для добавления, обновления и удаления полей."""

    def __init__(self, records: Sequence[Record]) -> None:
        self._records: list[Record] = [dict(record) for record in records]

    def add(
        self,
        name: str,
        value_or_func: ValueProvider,
        overwrite: bool = False,
    ) -> 'AttributeManager':
        """Добавляет новый атрибут во все записи менеджера."""
        self._records = add_attribute(
            self._records,
            name=name,
            value_or_func=value_or_func,
            overwrite=overwrite,
            inplace=True,
        )
        return self

    def update(
        self,
        name: str,
        value_or_func: ValueProvider,
        create_if_missing: bool = True,
    ) -> 'AttributeManager':
        """Обновляет существующий атрибут в записях менеджера."""
        self._records = update_attribute(
            self._records,
            name=name,
            value_or_func=value_or_func,
            create_if_missing=create_if_missing,
            inplace=True,
        )
        return self

    def remove(
        self,
        name: str,
        ignore_missing: bool = True,
    ) -> 'AttributeManager':
        """Удаляет атрибут из всех записей менеджера."""
        self._records = remove_attribute(
            self._records,
            name=name,
            ignore_missing=ignore_missing,
            inplace=True,
        )
        return self

    def rename(
        self,
        old_name: str,
        new_name: str,
        overwrite: bool = False,
    ) -> 'AttributeManager':
        """Переименовывает атрибут во всех записях менеджера."""
        self._records = rename_attribute(
            self._records,
            old_name=old_name,
            new_name=new_name,
            overwrite=overwrite,
            inplace=True,
        )
        return self

    def to_list(self) -> list[Record]:
        """Возвращает копию обработанного списка словарей."""
        return [dict(record) for record in self._records]
