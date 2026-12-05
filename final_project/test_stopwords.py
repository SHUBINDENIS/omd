"""Тесты для модуля stopwords."""

import pytest

from stopwords import (
    STOPWORDS,
    clean_text,
    clean_tokens,
    compute_document_tfidf,
    tokenize,
    top_tfidf_words_by_group,
    word_frequencies,
)


def test_tokenize_and_clean() -> None:
    text = 'For his discovery of the photoelectric effect (1921)!'
    tokens = tokenize(text)
    assert tokens == [
        'for', 'his', 'discovery', 'of', 'the', 'photoelectric', 'effect',
    ]

    cleaned = clean_tokens(tokens)
    assert cleaned == ['discovery', 'photoelectric', 'effect']
    assert clean_text(text) == cleaned
    assert clean_text(None) == []
    assert 'for' in STOPWORDS and 'the' in STOPWORDS
    assert 'chemistry' not in STOPWORDS


def test_word_frequencies_raw_and_cleaned() -> None:
    texts = [
        'for the discovery of quantum mechanics',
        'for the discovery of chemical bonds',
        None,
    ]
    raw_freq = word_frequencies(texts, remove_stopwords=False)
    assert raw_freq['for'] == 2
    assert raw_freq['the'] == 2

    clean_freq = word_frequencies(texts, remove_stopwords=True)
    assert 'for' not in clean_freq
    assert clean_freq['discovery'] == 2
    assert clean_freq['quantum'] == 1


def test_compute_document_tfidf_and_top_by_group() -> None:
    docs = [
        ['discovery', 'quantum', 'quantum'],
        ['discovery', 'chemical'],
        [],
    ]
    tfidf = compute_document_tfidf(docs)
    assert len(tfidf) == 3
    assert tfidf[0]['quantum'] > tfidf[0]['discovery']
    assert tfidf[2] == {}
    assert compute_document_tfidf([]) == []

    grouped: dict[str, list[str | None]] = {
        'Physics': [
            'for discovery of quantum fields',
            'for discovery of quantum optics',
        ],
        'Peace': [
            'for discovery and efforts for peace treaties',
            'for peace and human rights',
        ],
        'Empty': [None, 'for the of'],
    }
    top_words = top_tfidf_words_by_group(grouped, top_k=2)
    assert top_words['Physics'][0][0] == 'quantum'
    assert top_words['Peace'][0][0] == 'peace'
    assert top_words['Empty'] == []

    with pytest.raises(ValueError):
        top_tfidf_words_by_group(grouped, top_k=-1)
