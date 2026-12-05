"""Конфигурации и процессоры для лауреатов-людей и организаций."""

from collections.abc import Callable
from typing import Any

from json_dict_processing import ConfigMap, create_processor
from prizes_configs import prize_processor


def process_year(year_string: str | int | None) -> int | None:
    """Извлекает год как целое число из строки даты формата 'YYYY-MM-DD'.

    Поддерживает неполные даты вида '1942-00-00' и '1942'. Возвращает None,
    если значение пустое, некорректное или год равен нулю.
    """
    if year_string is None:
        return None
    if isinstance(year_string, bool):
        return None
    if isinstance(year_string, int):
        return year_string if year_string > 0 else None

    cleaned = year_string.strip()
    if not cleaned:
        return None

    year_part = cleaned.split('-', maxsplit=1)[0]
    if not year_part.isdigit():
        return None

    year = int(year_part)
    return year if year > 0 else None


CONFIG_PERSON: ConfigMap = {
    'id': ['id'],
    'name': ['knownName', 'en'],
    'gender': ['gender'],
    'birth_year': (['birth', 'date'], process_year),
    'country_birth': ['birth', 'place', 'country', 'en'],
    'country_now': ['birth', 'place', 'countryNow', 'en'],
    'prizes_relevant': (['nobelPrizes'], prize_processor()),
}

CONFIG_ORG: ConfigMap = {
    'id': ['id'],
    'name': ['orgName', 'en'],
    'founded_year': (['founded', 'date'], process_year),
    'country_founded': ['founded', 'place', 'country', 'en'],
    'country_now': ['founded', 'place', 'countryNow', 'en'],
    'prizes_relevant': (['nobelPrizes'], prize_processor()),
}


def person_processor() -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Создаёт процессор для данных о лауреатах-людях."""
    return create_processor(CONFIG_PERSON, list_processor=False)


def org_processor() -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Создаёт процессор для данных о лауреатах-организациях."""
    return create_processor(CONFIG_ORG, list_processor=False)


_PERSON_PROCESSOR = person_processor()
_ORG_PROCESSOR = org_processor()


def process_persons(laureate: dict[str, Any]) -> dict[str, Any]:
    """Обрабатывает запись о человеке-лауреате по CONFIG_PERSON."""
    return _PERSON_PROCESSOR(laureate)


def process_orgs(laureate: dict[str, Any]) -> dict[str, Any]:
    """Обрабатывает запись об организации-лауреате по CONFIG_ORG."""
    return _ORG_PROCESSOR(laureate)
