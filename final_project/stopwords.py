"""Конфиг английских стоп-слов, очистка мотиваций и расчёт TF-IDF."""

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Set as AbstractSet
import math
import re

TOKEN_PATTERN = re.compile(r'[a-z]+')

STOPWORDS: frozenset[str] = frozenset({
    'a', 'about', 'above', 'after', 'again', 'against', 'all', 'also', 'am',
    'an', 'and', 'any', 'are', 'as', 'at', 'be', 'because', 'been', 'before',
    'being', 'below', 'between', 'both', 'but', 'by', 'can', 'could', 'did',
    'do', 'does', 'doing', 'down', 'during', 'each', 'few', 'for', 'from',
    'further', 'had', 'has', 'have', 'having', 'he', 'her', 'here', 'hers',
    'herself', 'him', 'himself', 'his', 'how', 'i', 'if', 'in', 'into', 'is',
    'it', 'its', 'itself', 'just', 'may', 'me', 'might', 'more', 'most',
    'must', 'my', 'myself', 'no', 'nor', 'not', 'now', 'of', 'off', 'on',
    'once', 'one', 'only', 'or', 'other', 'our', 'ours', 'ourselves', 'out',
    'over', 'own', 'same', 'she', 'should', 'so', 'some', 'such', 'than',
    'that', 'the', 'their', 'theirs', 'them', 'themselves', 'then', 'there',
    'these', 'they', 'this', 'those', 'through', 'to', 'too', 'two', 'under',
    'until', 'up', 'very', 'was', 'we', 'were', 'what', 'when', 'where',
    'which', 'while', 'who', 'whom', 'whose', 'why', 'will', 'with', 'within',
    'without', 'would', 'you', 'your', 'yours', 'yourself', 'yourselves',
})


def tokenize(text: str | None) -> list[str]:
    """Разбивает текст на английские слова в нижнем регистре."""
    if not text:
        return []
    return TOKEN_PATTERN.findall(text.lower())


def clean_tokens(
    tokens: Iterable[str],
    stopwords: AbstractSet[str] = STOPWORDS,
    min_length: int = 2,
) -> list[str]:
    """Удаляет стоп-слова и слишком короткие токены."""
    return [
        token
        for token in tokens
        if len(token) >= min_length and token not in stopwords
    ]


def clean_text(
    text: str | None,
    stopwords: AbstractSet[str] = STOPWORDS,
    min_length: int = 2,
) -> list[str]:
    """Токенизирует и очищает текст мотивации от стоп-слов."""
    return clean_tokens(
        tokenize(text),
        stopwords=stopwords,
        min_length=min_length,
    )


def word_frequencies(
    texts: Iterable[str | None],
    remove_stopwords: bool = False,
    stopwords: AbstractSet[str] = STOPWORDS,
    min_length: int = 1,
) -> Counter[str]:
    """Подсчитывает частоты слов в корпусе текстов."""
    counter: Counter[str] = Counter()
    for text in texts:
        tokens = tokenize(text)
        if remove_stopwords:
            tokens = clean_tokens(
                tokens,
                stopwords=stopwords,
                min_length=max(min_length, 2),
            )
        elif min_length > 1:
            tokens = [token for token in tokens if len(token) >= min_length]
        counter.update(tokens)
    return counter


def compute_document_tfidf(
    tokenized_docs: list[list[str]],
) -> list[dict[str, float]]:
    """Считает TF-IDF по каждому документу корпуса со сглаженным IDF.

    Формулы:
    - ``TF(t, d) = count(t, d) / len(d)``
    - ``IDF(t) = ln((1 + N) / (1 + df(t))) + 1``
    """
    n_docs = len(tokenized_docs)
    if n_docs == 0:
        return []

    doc_freq: Counter[str] = Counter()
    for tokens in tokenized_docs:
        doc_freq.update(set(tokens))

    idf: dict[str, float] = {
        term: math.log((1 + n_docs) / (1 + df)) + 1.0
        for term, df in doc_freq.items()
    }

    tfidf_docs: list[dict[str, float]] = []
    for tokens in tokenized_docs:
        if not tokens:
            tfidf_docs.append({})
            continue
        term_counts = Counter(tokens)
        doc_len = len(tokens)
        tfidf_docs.append({
            term: (count / doc_len) * idf[term]
            for term, count in term_counts.items()
        })
    return tfidf_docs


def top_tfidf_words_by_group(
    grouped_texts: Mapping[str, Iterable[str | None]],
    top_k: int = 10,
    stopwords: AbstractSet[str] = STOPWORDS,
    min_length: int = 2,
) -> dict[str, list[tuple[str, float]]]:
    """Находит топ-K характерных слов по среднему TF-IDF внутри каждой группы.

    IDF оценивается по всему корпусу мотиваций всех категорий, поэтому слова,
    встречающиеся повсеместно (например, 'discovery' или 'work'), получают
    меньший вес по сравнению с терминами конкретной области.
    """
    if top_k < 0:
        raise ValueError('Параметр top_k не может быть отрицательным.')

    doc_groups: list[str] = []
    tokenized_docs: list[list[str]] = []
    group_doc_counts: Counter[str] = Counter()

    for group_name, texts in grouped_texts.items():
        for text in texts:
            tokens = clean_text(
                text,
                stopwords=stopwords,
                min_length=min_length,
            )
            if not tokens:
                continue
            doc_groups.append(group_name)
            tokenized_docs.append(tokens)
            group_doc_counts[group_name] += 1

    tfidf_docs = compute_document_tfidf(tokenized_docs)
    group_sums: dict[str, dict[str, float]] = defaultdict(
        lambda: defaultdict(float)
    )
    for group_name, weights in zip(doc_groups, tfidf_docs):
        for term, score in weights.items():
            group_sums[group_name][term] += score

    result: dict[str, list[tuple[str, float]]] = {}
    for group_name in grouped_texts:
        n_group_docs = group_doc_counts.get(group_name, 0)
        if n_group_docs == 0:
            result[group_name] = []
            continue
        averaged = [
            (term, total_score / n_group_docs)
            for term, total_score in group_sums[group_name].items()
        ]
        averaged.sort(key=lambda item: (-item[1], item[0]))
        result[group_name] = averaged[:top_k]
    return result
