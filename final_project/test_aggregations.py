"""Тесты для модуля aggregations."""

from typing import Any

import pytest

from aggregations import (
    agg_count,
    agg_max,
    agg_mean,
    agg_median,
    agg_min,
    count_missing,
    count_records,
    extract_numeric_values,
    max_value,
    mean_value,
    median_value,
    min_value,
    missing_ratios,
    top_n_by_value,
    top_n_records,
)


RECORDS: list[dict[str, Any]] = [
    {'name': 'A', 'age': 30},
    {'name': 'B', 'age': 40},
    {'name': 'C', 'age': 80},
    {'name': 'D', 'age': None},
    {'name': 'E', 'age': True},
]


def test_extract_numeric_values_ignores_none_and_bool() -> None:
    assert extract_numeric_values(RECORDS, 'age') == [30, 40, 80]


def test_basic_statistics_and_aggregators() -> None:
    assert count_records(RECORDS) == 5
    assert count_records(RECORDS, 'age') == 4
    assert mean_value(RECORDS, 'age') == pytest.approx(50.0)
    assert median_value(RECORDS, 'age') == pytest.approx(40.0)
    assert min_value(RECORDS, 'age') == 30
    assert max_value(RECORDS, 'age') == 80

    assert agg_count()(RECORDS) == 5
    assert agg_mean('age')(RECORDS) == pytest.approx(50.0)
    assert agg_median('age')(RECORDS) == pytest.approx(40.0)
    assert agg_min('age')(RECORDS) == 30
    assert agg_max('age')(RECORDS) == 80


def test_statistics_on_empty_or_missing() -> None:
    empty: list[dict[str, object]] = []
    assert mean_value(empty, 'age') is None
    assert median_value(empty, 'age') is None
    assert min_value(empty, 'age') is None
    assert max_value(empty, 'age') is None


def test_count_missing_and_ratios() -> None:
    rows: list[dict[str, Any]] = [
        {'id': '1', 'name': 'Alice', 'country': 'USA'},
        {'id': '2', 'name': '', 'country': None},
        {'id': '3', 'name': 'Bob'},
        {'id': '4', 'name': 'Carol', 'country': 'UK'},
    ]
    assert count_missing(rows) == {'id': 0, 'name': 1, 'country': 2}
    assert missing_ratios(rows) == {'id': 0.0, 'name': 0.25, 'country': 0.5}
    assert missing_ratios([], fields=['id']) == {'id': 0.0}


def test_top_n_by_value_and_records() -> None:
    counts = {'UK': 20, 'USA': 50, 'Germany': 20, 'Broken': None}
    assert top_n_by_value(counts, n=2) == [('USA', 50), ('Germany', 20)]
    assert top_n_by_value(counts, n=2, reverse=False) == [
        ('Germany', 20),
        ('UK', 20),
    ]

    top_oldest = top_n_records(RECORDS, 'age', n=2)
    assert [row['name'] for row in top_oldest] == ['C', 'B']

    with pytest.raises(ValueError):
        top_n_by_value(counts, n=-1)
    with pytest.raises(ValueError):
        top_n_records(RECORDS, 'age', n=-1)
