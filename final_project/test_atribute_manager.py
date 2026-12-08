"""Тесты для модуля atribute_manager."""

import pytest

from atribute_manager import (
    AttributeManager,
    add_attribute,
    remove_attribute,
    rename_attribute,
    update_attribute,
)


def test_add_attribute_callable_and_non_destructive() -> None:
    source = [
        {'name': 'Marie', 'birth_year': 1867, 'award_year': 1903},
        {'name': 'Albert', 'birth_year': 1879, 'award_year': 1921},
    ]
    enriched = add_attribute(
        source,
        'age',
        lambda row: row['award_year'] - row['birth_year'],
    )
    assert [row['age'] for row in enriched] == [36, 42]
    assert 'age' not in source[0]

    with pytest.raises(ValueError):
        add_attribute(enriched, 'age', 0, overwrite=False)


def test_update_remove_and_rename_attribute() -> None:
    source = [{'id': '1', 'old': 10}, {'id': '2', 'old': 20}]

    updated = update_attribute(source, 'old', lambda row: row['old'] + 5)
    assert [row['old'] for row in updated] == [15, 25]

    with pytest.raises(KeyError):
        update_attribute(source, 'missing', 1, create_if_missing=False)

    renamed = rename_attribute(updated, 'old', 'value')
    assert renamed == [{'id': '1', 'value': 15}, {'id': '2', 'value': 25}]

    with pytest.raises(ValueError):
        rename_attribute([{'a': 1, 'b': 2}], 'a', 'b', overwrite=False)

    cleaned = remove_attribute(renamed, 'value')
    assert cleaned == [{'id': '1'}, {'id': '2'}]

    with pytest.raises(KeyError):
        remove_attribute(cleaned, 'value', ignore_missing=False)


def test_attribute_manager_fluent_chain() -> None:
    original = [
        {'name': 'A', 'birth_year': 1900, 'first_award': 1950, 'tmp': True},
        {'name': 'B', 'birth_year': 1950, 'first_award': 1985, 'tmp': False},
    ]
    result = (
        AttributeManager(original)
        .add('age', lambda row: row['first_award'] - row['birth_year'])
        .update('age', lambda row: row['age'] + 1)
        .rename('age', 'age_plus_one')
        .remove('tmp')
        .to_list()
    )
    assert result == [
        {
            'name': 'A',
            'birth_year': 1900,
            'first_award': 1950,
            'age_plus_one': 51,
        },
        {
            'name': 'B',
            'birth_year': 1950,
            'first_award': 1985,
            'age_plus_one': 36,
        },
    ]
    # Исходный список не мутировался.
    assert 'tmp' in original[0]
    assert 'age_plus_one' not in original[0]
