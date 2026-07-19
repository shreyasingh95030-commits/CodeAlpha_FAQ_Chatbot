"""Similarity matching strategies for FAQ lookup.

`MatchingStrategy` only knows about already-preprocessed strings — it has
no idea preprocessing even exists. That keeps each class to a single
responsibility, and lets new strategies (fuzzy matching, embeddings, ...)
be dropped in later by implementing the same small interface, without
modifying `FAQChatbot` (Open-Closed, Liskov Substitution).
"""

from abc import ABC, abstractmethod
from typing import List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class MatchingStrategy(ABC):
    """Abstraction over "find the FAQ entries most similar to a query"."""

    @abstractmethod
    def fit(self, corpus: List[str]) -> None:
        """Index a corpus of preprocessed FAQ questions."""
        raise NotImplementedError

    @abstractmethod
    def top_matches(self, query: str, k: int = 1) -> List[Tuple[int, float]]:
        """Return up to `k` (corpus_index, similarity_score) pairs, best first."""
        raise NotImplementedError


class TfidfCosineMatcher(MatchingStrategy):
    """Classic TF-IDF vector space model scored with cosine similarity."""

    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self._corpus_matrix = None

    def fit(self, corpus: List[str]) -> None:
        if not corpus:
            raise ValueError("Cannot fit a matcher on an empty corpus.")
        self._corpus_matrix = self._vectorizer.fit_transform(corpus)

    def top_matches(self, query: str, k: int = 1) -> List[Tuple[int, float]]:
        if self._corpus_matrix is None:
            raise RuntimeError("Matcher must be fit() before matching.")

        query_vector = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self._corpus_matrix)[0]

        ranked_indices = scores.argsort()[::-1][:k]
        return [(int(i), float(scores[i])) for i in ranked_indices]
