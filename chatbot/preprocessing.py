"""Text preprocessing for FAQ matching.

Defines a small abstraction (`TextPreprocessor`) so the matching engine
depends on a contract rather than a concrete NLP library. This keeps the
door open to swapping NLTK for spaCy (or anything else) later without
touching any other module (Dependency Inversion / Open-Closed).
"""

import re
from abc import ABC, abstractmethod

import nltk

_REQUIRED_NLTK_RESOURCES = [
    ("tokenizers/punkt", "punkt"),
    ("tokenizers/punkt_tab", "punkt_tab"),
    ("corpora/stopwords", "stopwords"),
    ("corpora/wordnet", "wordnet"),
    ("corpora/omw-1.4", "omw-1.4"),
]


def ensure_nltk_data() -> None:
    """Download any missing NLTK corpora/models (only happens once per machine)."""
    for resource_path, package_name in _REQUIRED_NLTK_RESOURCES:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(package_name, quiet=True)


class TextPreprocessor(ABC):
    """Abstraction for turning raw user/FAQ text into a normalized form."""

    @abstractmethod
    def preprocess(self, text: str) -> str:
        """Return a cleaned, normalized version of `text`."""
        raise NotImplementedError


class NLTKTextPreprocessor(TextPreprocessor):
    """Lowercases, strips punctuation, removes stopwords, and lemmatizes."""

    _NON_ALPHANUMERIC = re.compile(r"[^a-z0-9\s]")

    def __init__(self) -> None:
        ensure_nltk_data()
        from nltk.corpus import stopwords
        from nltk.stem import WordNetLemmatizer

        self._stopwords = set(stopwords.words("english"))
        self._lemmatizer = WordNetLemmatizer()

    def preprocess(self, text: str) -> str:
        text = text.lower()
        text = self._NON_ALPHANUMERIC.sub(" ", text)
        tokens = nltk.word_tokenize(text)
        lemmas = [
            self._lemmatizer.lemmatize(token)
            for token in tokens
            if token not in self._stopwords
        ]
        return " ".join(lemmas)
