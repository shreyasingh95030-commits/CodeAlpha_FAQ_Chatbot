"""The chatbot's orchestration layer.

`FAQChatbot` depends only on the three abstractions it needs
(`FAQRepository`, `TextPreprocessor`, `MatchingStrategy`) rather than
concrete classes, so any combination of implementations can be injected
via the constructor (Dependency Inversion). Its single responsibility is
deciding *what to answer*, not *how to store data* or *how to compute
similarity* — that logic lives in the collaborators above it.

Each FAQ entry can list several alternate phrasings ("patterns") of the
same question. The matcher is fit over every pattern from every entry,
which is what lets a paraphrase like "get my money back" reach the
"return policy" entry even though it shares no words with its canonical
question — some *other* phrasing of that same entry does. The engine
then aggregates pattern-level scores back up to entry-level ones.
"""

from typing import List, Tuple

from chatbot.matching import MatchingStrategy
from chatbot.models import ChatResponse
from chatbot.preprocessing import TextPreprocessor
from chatbot.repository import FAQRepository

FALLBACK_ANSWER = (
    "I'm not quite sure I understood that. Could you rephrase your question, "
    "or pick one of the suggestions below?"
)


class FAQChatbot:
    def __init__(
        self,
        repository: FAQRepository,
        preprocessor: TextPreprocessor,
        matcher: MatchingStrategy,
        confidence_threshold: float = 0.3,
        suggestion_count: int = 3,
    ) -> None:
        self._entries = repository.get_all()
        self._preprocessor = preprocessor
        self._matcher = matcher
        self._confidence_threshold = confidence_threshold
        self._suggestion_count = suggestion_count

        self._pattern_texts: List[str] = []
        self._pattern_entry_index: List[int] = []

        for entry_index, entry in enumerate(self._entries):
            patterns = entry.patterns if entry.patterns else [entry.question]
            for pattern in patterns:
                cleaned = self._preprocessor.preprocess(pattern)
                self._pattern_texts.append(cleaned)
                self._pattern_entry_index.append(entry_index)

        self._matcher.fit(self._pattern_texts)

    def get_response(self, user_message: str) -> ChatResponse:
        cleaned_message = self._preprocessor.preprocess(user_message)

        if not cleaned_message:
            return self._fallback_response(confidence=0.0)

        if cleaned_message in self._pattern_texts:
            pattern_index = self._pattern_texts.index(cleaned_message)
            entry_index = self._pattern_entry_index[pattern_index]
            return self._answer_from_entry(entry_index, confidence=1.0)

        ranked_entries = self._rank_entries(cleaned_message, limit=self._suggestion_count)
        best_entry_index, best_score = ranked_entries[0]

        if best_score < self._confidence_threshold:
            suggestions = [
                self._entries[entry_index].question
                for entry_index, score in ranked_entries
                if score > 0
            ][: self._suggestion_count]
            return self._fallback_response(confidence=best_score, suggestions=suggestions)

        return self._answer_from_entry(best_entry_index, confidence=best_score)

    def starter_questions(self, count: int = 4) -> List[str]:
        """A handful of sample questions to show new users, one per category where possible."""
        seen_categories = set()
        picks: List[str] = []
        for entry in self._entries:
            if entry.category in seen_categories:
                continue
            seen_categories.add(entry.category)
            picks.append(entry.question)
            if len(picks) == count:
                break
        return picks

    def _rank_entries(self, cleaned_message: str, limit: int) -> List[Tuple[int, float]]:
        """Best cosine-similarity score per FAQ entry, across all of its patterns."""
        raw_matches = self._matcher.top_matches(
            cleaned_message, k=min(len(self._pattern_texts), max(limit, 1) * 5)
        )

        best_score_by_entry = {}
        for pattern_index, score in raw_matches:
            entry_index = self._pattern_entry_index[pattern_index]
            if entry_index not in best_score_by_entry or score > best_score_by_entry[entry_index]:
                best_score_by_entry[entry_index] = score

        ranked = sorted(best_score_by_entry.items(), key=lambda pair: pair[1], reverse=True)
        return ranked[:limit] if ranked else [(0, 0.0)]

    def _answer_from_entry(self, index: int, confidence: float) -> ChatResponse:
        entry = self._entries[index]
        return ChatResponse(
            answer=entry.answer,
            confidence=confidence,
            matched_question=entry.question,
            is_fallback=False,
            suggestions=[],
        )

    def _fallback_response(self, confidence: float, suggestions: List[str] = None) -> ChatResponse:
        return ChatResponse(
            answer=FALLBACK_ANSWER,
            confidence=confidence,
            matched_question=None,
            is_fallback=True,
            suggestions=suggestions or self.starter_questions(self._suggestion_count),
        )
