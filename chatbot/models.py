"""Data structures shared across the chatbot package."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class FAQEntry:
    """A single FAQ question/answer pair.

    `patterns` holds alternate ways a user might phrase this same question
    (an "intent matching" style hint list). If empty, the canonical
    `question` is used as the only pattern.
    """

    question: str
    answer: str
    category: str = "general"
    patterns: List[str] = field(default_factory=list)


@dataclass
class ChatResponse:
    """The result returned by the chatbot engine for a user message."""

    answer: str
    confidence: float
    matched_question: Optional[str]
    is_fallback: bool
    suggestions: List[str] = field(default_factory=list)
