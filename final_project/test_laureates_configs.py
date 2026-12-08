"""Тесты для модуля laureates_configs."""

import pytest

from laureates_configs import (
    CONFIG_ORG,
    CONFIG_PERSON,
    org_processor,
    person_processor,
    process_orgs,
    process_persons,
    process_year,
)


@pytest.mark.parametrize(
    ('raw_value', 'expected'),
    [
        ('1943-11-07', 1943),
        ('1942-00-00', 1942),
        ('1901', 1901),
        (' 1922-06-19 ', 1922),
        (1950, 1950),
        ('0000-00-00', None),
        (0, None),
        ('', None),
        ('unknown', None),
        (None, None),
        (True, None),
    ],
)
def test_process_year(raw_value: object, expected: int | None) -> None:
    assert process_year(raw_value) == expected  # type: ignore[arg-type]


def test_configs_contain_required_fields() -> None:
    assert set(CONFIG_PERSON.keys()) == {
        'id',
        'name',
        'gender',
        'birth_year',
        'country_birth',
        'country_now',
        'prizes_relevant',
    }
    assert set(CONFIG_ORG.keys()) == {
        'id',
        'name',
        'founded_year',
        'country_founded',
        'country_now',
        'prizes_relevant',
    }


def test_person_processor_and_process_persons() -> None:
    raw_person = {
        'id': '745',
        'knownName': {'en': 'A. Michael Spence'},
        'gender': 'male',
        'birth': {
            'date': '1943-11-07',
            'place': {
                'country': {'en': 'USA'},
                'countryNow': {'en': 'USA'},
            },
        },
        'nobelPrizes': [
            {
                'prizeAmount': 10000000,
                'prizeAmountAdjusted': 15547541,
                'awardYear': '2001',
                'category': {'en': 'Economic Sciences'},
                'prizeStatus': 'received',
                'motivation': {'en': 'for their analyses of markets'},
            }
        ],
    }
    expected = {
        'id': '745',
        'name': 'A. Michael Spence',
        'gender': 'male',
        'birth_year': 1943,
        'country_birth': 'USA',
        'country_now': 'USA',
        'prizes_relevant': [
            {
                'prize_amount': 10000000,
                'prize_amount_adjusted': 15547541,
                'award_year': 2001,
                'category_en': 'Economic Sciences',
                'prize_status': 'received',
                'motivation': 'for their analyses of markets',
            }
        ],
    }
    assert person_processor()(raw_person) == expected
    assert process_persons(raw_person) == expected


def test_org_processor_and_process_orgs() -> None:
    raw_org = {
        'id': '482',
        'orgName': {'en': 'International Committee of the Red Cross'},
        'founded': {
            'date': '1863-02-17',
            'place': {
                'country': {'en': 'Switzerland'},
                'countryNow': {'en': 'Switzerland'},
            },
        },
        'nobelPrizes': [
            {
                'prizeAmount': 133823,
                'prizeAmountAdjusted': 4680970,
                'awardYear': '1917',
                'category': {'en': 'Peace'},
                'prizeStatus': 'received',
                'motivation': {
                    'en': 'for the efforts to take care of wounded',
                },
            }
        ],
    }
    expected = {
        'id': '482',
        'name': 'International Committee of the Red Cross',
        'founded_year': 1863,
        'country_founded': 'Switzerland',
        'country_now': 'Switzerland',
        'prizes_relevant': [
            {
                'prize_amount': 133823,
                'prize_amount_adjusted': 4680970,
                'award_year': 1917,
                'category_en': 'Peace',
                'prize_status': 'received',
                'motivation': 'for the efforts to take care of wounded',
            }
        ],
    }
    assert org_processor()(raw_org) == expected
    assert process_orgs(raw_org) == expected


def test_person_with_missing_nested_fields() -> None:
    raw_person = {
        'id': '999',
        'knownName': {'en': 'Unknown Birth'},
        'gender': 'female',
    }
    processed = process_persons(raw_person)
    assert processed['birth_year'] is None
    assert processed['country_birth'] is None
    assert processed['country_now'] is None
    assert processed['prizes_relevant'] is None
