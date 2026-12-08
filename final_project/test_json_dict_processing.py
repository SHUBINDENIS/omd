"""Тесты для модуля json_dict_processing."""

from typing import Any

import pytest

from json_dict_processing import (
    ConfigMap,
    create_processor,
    extract_nested_value,
    process_dictionary_with_config,
    process_list_of_dicts_with_config,
)


def test_extract_nested_value_dict_and_list() -> None:
    sample = {
        'birth': {
            'place': {
                'country': {'en': 'Denmark'},
            },
        },
        'items': [{'name': 'first'}, {'name': 'second'}],
    }
    assert (
        extract_nested_value(sample, ['birth', 'place', 'country', 'en'])
        == 'Denmark'
    )
    assert extract_nested_value(sample, ['items', 1, 'name']) == 'second'
    assert extract_nested_value(sample, ['items', -1, 'name']) == 'second'
    assert extract_nested_value(sample, []) == sample


@pytest.mark.parametrize(
    'keys',
    [
        ['missing'],
        ['birth', 'missing', 'en'],
        ['birth', 'place', 'country', 'en', 'too_deep'],
        ['items', 10],
        ['items', -10],
        ['items', True],
        ['items', 'not_an_index'],
    ],
)
def test_extract_nested_value_missing_returns_none(
    keys: list[str | int],
) -> None:
    sample = {
        'birth': {'place': {'country': {'en': 'Denmark'}}},
        'items': [{'name': 'first'}],
    }
    assert extract_nested_value(sample, keys) is None
    assert extract_nested_value(None, ['a']) is None


def test_process_dictionary_with_config_raw_and_transform() -> None:
    raw: dict[str, Any] = {
        'id': '745',
        'knownName': {'en': 'A. Michael Spence'},
        'year': '2001',
    }
    config: ConfigMap = {
        'id': ['id'],
        'name': ['knownName', 'en'],
        'year_int': (['year'], int),
        'missing_raw': ['unknown', 'field'],
        'missing_transformed': (['unknown', 'year'], int),
    }
    result = process_dictionary_with_config(raw, config)
    assert result == {
        'id': '745',
        'name': 'A. Michael Spence',
        'year_int': 2001,
        'missing_raw': None,
        'missing_transformed': None,
    }


def test_process_dictionary_with_config_invalid_inputs() -> None:
    bad_dict: object = 'not a dict'
    with pytest.raises(TypeError):
        process_dictionary_with_config(bad_dict, {})  # type: ignore[arg-type]

    bad_tuple_rule: dict[str, object] = {'a': (['a'], 'not_callable')}
    with pytest.raises(ValueError):
        process_dictionary_with_config(
            {'a': 1},
            bad_tuple_rule,  # type: ignore[arg-type]
        )

    bad_type_rule: dict[str, object] = {'a': 'invalid'}
    with pytest.raises(TypeError):
        process_dictionary_with_config(
            {'a': 1},
            bad_type_rule,  # type: ignore[arg-type]
        )


def test_process_list_of_dicts_with_config() -> None:
    items: list[dict[str, Any]] = [
        {'awardYear': '1975', 'category': {'en': 'Physics'}},
        {'awardYear': '2001', 'category': {'en': 'Economic Sciences'}},
    ]
    config: ConfigMap = {
        'year': (['awardYear'], int),
        'category': ['category', 'en'],
    }
    assert process_list_of_dicts_with_config(items, config) == [
        {'year': 1975, 'category': 'Physics'},
        {'year': 2001, 'category': 'Economic Sciences'},
    ]
    assert process_list_of_dicts_with_config([], config) == []
    assert process_list_of_dicts_with_config(None, config) == []


def test_create_processor_dict_and_list_modes() -> None:
    config = {'val': (['nested', 'x'], lambda x: x * 2)}

    dict_proc = create_processor(config, list_processor=False)
    list_proc = create_processor(config, list_processor=True)

    assert dict_proc({'nested': {'x': 5}}) == {'val': 10}
    assert list_proc([{'nested': {'x': 3}}, {'nested': {}}]) == [
        {'val': 6},
        {'val': None},
    ]
