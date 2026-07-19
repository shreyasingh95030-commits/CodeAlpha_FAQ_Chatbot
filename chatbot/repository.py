"""Data access layer for FAQ entries.

`FAQRepository` is the abstraction the rest of the app depends on. Today
there's a single JSON-backed implementation, but a database-backed one
could be added later by implementing the same interface, with no changes
required anywhere else (Open-Closed / Dependency Inversion).
"""

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from chatbot.models import FAQEntry


class FAQRepository(ABC):
    """Abstraction over "somewhere FAQ entries are stored"."""

    @abstractmethod
    def get_all(self) -> List[FAQEntry]:
        """Return every FAQ entry available."""
        raise NotImplementedError


class JSONFAQRepository(FAQRepository):
    """Loads FAQ entries from a JSON file of {question, answer, category} objects."""

    def __init__(self, file_path: str) -> None:
        self._file_path = Path(file_path)
        self._entries: List[FAQEntry] = []

    def get_all(self) -> List[FAQEntry]:
        if not self._entries:
            self._entries = self._load()
        return self._entries

    def _load(self) -> List[FAQEntry]:
        if not self._file_path.exists():
            raise FileNotFoundError(f"FAQ data file not found: {self._file_path}")

        with self._file_path.open(encoding="utf-8") as handle:
            raw_entries = json.load(handle)

        if not raw_entries:
            raise ValueError(f"FAQ data file is empty: {self._file_path}")

        return [
            FAQEntry(
                question=item["question"],
                answer=item["answer"],
                category=item.get("category", "general"),
                patterns=item.get("patterns", []),
            )
            for item in raw_entries
        ]
