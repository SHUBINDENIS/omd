"""Тесты для модуля prizes_configs."""

from typing import Any

from prizes_configs import CONFIG_PRIZE, prize_processor


def test_config_prize_contains_expected_keys() -> None:
    expected_keys = {
        'prize_amount',
        'prize_amount_adjusted',
        'award_year',
        'category_en',
        'prize_status',
        'motivation',
    }
    assert set(CONFIG_PRIZE.keys()) == expected_keys


def test_prize_processor_full_and_partial_records() -> None:
    processor = prize_processor()
    raw_prizes: list[dict[str, Any]] = [
        {
            'prizeAmount': 10000000,
            'prizeAmountAdjusted': 15547541,
            'awardYear': '2001',
            'category': {'en': 'Economic Sciences', 'se': 'Ekonomi'},
            'prizeStatus': 'received',
            'motivation': {
                'en': 'for their analyses of markets with asymmetric info',
            },
        },
        {
            'awardYear': '1964',
            'category': {'en': 'Literature'},
            'prizeStatus': 'declined',
        },
    ]
    processed = processor(raw_prizes)
    assert processed == [
        {
            'prize_amount': 10000000,
            'prize_amount_adjusted': 15547541,
            'award_year': 2001,
            'category_en': 'Economic Sciences',
            'prize_status': 'received',
            'motivation': 'for their analyses of markets with asymmetric info',
        },
        {
            'prize_amount': None,
            'prize_amount_adjusted': None,
            'award_year': 1964,
            'category_en': 'Literature',
            'prize_status': 'declined',
            'motivation': None,
        },
    ]


def test_prize_processor_empty_or_none() -> None:
    processor = prize_processor()
    assert processor([]) == []
    assert processor(None) == []
