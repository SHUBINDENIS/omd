"""Утилиты для извлечения и преобразования полей из вложенных JSON-словарей."""

from collections.abc import Callable, Mapping, Sequence
from typing import Any

PathSpec = Sequence[str | int]
FieldRule = PathSpec | tuple[PathSpec, Callable[[Any], Any]]
ConfigMap = Mapping[str, FieldRule]


def extract_nested_value(obj: Any, keys: PathSpec) -> Any:
    """Извлекает значение из вложенных словарей и списков по цепочке ключей.

    Если на любом шаге объект равен None, ключ отсутствует или индекс выходит
    за пределы списка, возвращает None.
    """
    current = obj
    for key in keys:
        if isinstance(current, dict):
            if key not in current:
                return None
            current = current[key]
        elif isinstance(current, list) and isinstance(key, int):
            if key < -len(current) or key >= len(current):
                return None
            current = current[key]
        else:
            return None
    return current


def process_dictionary_with_config(
    dictionary: dict[str, Any],
    config: ConfigMap,
) -> dict[str, Any]:
    """Преобразует вложенный словарь в плоский словарь по заданному конфигу.

    Формат конфига:
    - ``{'attr': ['key1', 'key2']}`` — значение берётся без преобразования;
    - ``{'attr': (['key1', 'key2'], func)}`` — к извлечённому не-None значению
      применяется ``func``.
    """
    if not isinstance(dictionary, dict):
        raise TypeError('dictionary должен быть экземпляром dict.')

    result: dict[str, Any] = {}
    for attribute, rule in config.items():
        if isinstance(rule, tuple):
            if len(rule) != 2 or not callable(rule[1]):
                raise ValueError(
                    f'Некорректное правило для атрибута {attribute!r}: '
                    'ожидается кортеж (path, callable).'
                )
            path, transform = rule
            raw_value = extract_nested_value(dictionary, path)
            result[attribute] = (
                None if raw_value is None else transform(raw_value)
            )
        elif isinstance(rule, list):
            result[attribute] = extract_nested_value(dictionary, rule)
        else:
            raise TypeError(
                f'Правило для атрибута {attribute!r} должно быть list '
                'или tuple(list, callable).'
            )
    return result


def process_list_of_dicts_with_config(
    list_of_dicts: list[dict[str, Any]] | None,
    config: ConfigMap,
) -> list[dict[str, Any]]:
    """Обрабатывает список вложенных словарей с помощью одного конфига."""
    if not list_of_dicts:
        return []
    return [
        process_dictionary_with_config(item, config)
        for item in list_of_dicts
    ]


def create_processor(
    config: ConfigMap,
    list_processor: bool = False,
) -> Callable[[Any], Any]:
    """Создаёт функцию-процессор с предзагруженной конфигурацией.

    При ``list_processor=True`` возвращаемая функция обрабатывает список
    словарей, иначе — один словарь.
    """
    if list_processor:
        def _process_list(
            items: list[dict[str, Any]] | None,
        ) -> list[dict[str, Any]]:
            return process_list_of_dicts_with_config(items, config)

        return _process_list

    def _process_dict(item: dict[str, Any]) -> dict[str, Any]:
        return process_dictionary_with_config(item, config)

    return _process_dict
