"""Тесты для модуля dataset_helpers."""

from typing import Any

import pytest

from aggregations import agg_count, agg_mean
from dataset_helpers import (
    aggregate_groups,
    apply_aggregations,
    explode_attribute,
    filter_by_conditions,
    filter_by_predicate,
    group_by_attributes,
)


SAMPLE_DATA: list[dict[str, Any]] = [
    {'name': 'Alice', 'country': 'USA', 'age': 25},
    {'name': 'Bob', 'country': 'UK', 'age': 30},
    {'name': 'Charlie', 'country': 'USA', 'age': 25},
    {'name': 'Diana', 'country': None, 'age': 40},
]


def test_filter_by_conditions_exact_and_callable() -> None:
    usa = filter_by_conditions(SAMPLE_DATA, {'country': 'USA'})
    assert [row['name'] for row in usa] == ['Alice', 'Charlie']

    older_usa = filter_by_conditions(
        SAMPLE_DATA,
        {'country': 'USA', 'age': lambda age: age is not None and age >= 25},
    )
    assert len(older_usa) == 2

    none_match = filter_by_conditions(SAMPLE_DATA, {'country': 'France'})
    assert none_match == []


def test_filter_by_predicate() -> None:
    filtered = filter_by_predicate(
        SAMPLE_DATA,
        lambda row: row['age'] >= 30 and row['country'] is not None,
    )
    assert [row['name'] for row in filtered] == ['Bob']


def test_group_by_attributes_matches_spec() -> None:
    grouped = group_by_attributes(SAMPLE_DATA[:3], ['country', 'age'])
    assert grouped == {
        ('USA', 25): [
            {'name': 'Alice', 'country': 'USA', 'age': 25},
            {'name': 'Charlie', 'country': 'USA', 'age': 25},
        ],
        ('UK', 30): [
            {'name': 'Bob', 'country': 'UK', 'age': 30},
        ],
    }


def test_group_by_attributes_drop_missing_and_validation() -> None:
    grouped = group_by_attributes(SAMPLE_DATA, ['country'], drop_missing=True)
    assert set(grouped.keys()) == {('USA',), ('UK',)}

    with pytest.raises(ValueError):
        group_by_attributes(SAMPLE_DATA, [])


def test_apply_and_aggregate_groups() -> None:
    grouped = group_by_attributes(SAMPLE_DATA, ['country'], drop_missing=True)
    counts = aggregate_groups(grouped, agg_count())
    assert counts == {('USA',): 2, ('UK',): 1}

    multi = aggregate_groups(
        grouped,
        {'count': agg_count(), 'mean_age': agg_mean('age')},
    )
    assert multi == {
        ('USA',): {'count': 2, 'mean_age': 25.0},
        ('UK',): {'count': 1, 'mean_age': 30.0},
    }

    overall = apply_aggregations(SAMPLE_DATA, {'n': agg_count()})
    assert overall == {'n': 4}


def test_explode_attribute() -> None:
    laureates: list[dict[str, Any]] = [
        {
            'id': '6',
            'name': 'Marie Curie',
            'prizes_relevant': [
                {'award_year': 1903, 'category_en': 'Physics'},
                {'award_year': 1911, 'category_en': 'Chemistry'},
            ],
        },
        {
            'id': '999',
            'name': 'No Prizes',
            'prizes_relevant': [],
        },
    ]
    rows = explode_attribute(laureates, 'prizes_relevant')
    assert rows == [
        {
            'id': '6',
            'name': 'Marie Curie',
            'award_year': 1903,
            'category_en': 'Physics',
        },
        {
            'id': '6',
            'name': 'Marie Curie',
            'award_year': 1911,
            'category_en': 'Chemistry',
        },
    ]
