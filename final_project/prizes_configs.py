"""Конфигурация и процессор для обработки списка Нобелевских премий."""

from collections.abc import Callable
from typing import Any

from json_dict_processing import ConfigMap, create_processor

CONFIG_PRIZE: ConfigMap = {
    'prize_amount': ['prizeAmount'],
    'prize_amount_adjusted': ['prizeAmountAdjusted'],
    'award_year': (['awardYear'], int),
    'category_en': ['category', 'en'],
    'prize_status': ['prizeStatus'],
    'motivation': ['motivation', 'en'],
}


def prize_processor() -> Callable[
    [list[dict[str, Any]] | None],
    list[dict[str, Any]],
]:
    """Возвращает процессор для обработки списка призов одного лауреата."""
    return create_processor(CONFIG_PRIZE, list_processor=True)
