import unittest

from chatbot.engine import FAQChatbot, FALLBACK_ANSWER
from chatbot.matching import TfidfCosineMatcher
from chatbot.models import FAQEntry
from chatbot.preprocessing import NLTKTextPreprocessor
from chatbot.repository import FAQRepository


class FakeFAQRepository(FAQRepository):
    """In-memory repository so engine tests don't depend on data/faqs.json."""

    def __init__(self, entries):
        self._entries = entries

    def get_all(self):
        return self._entries


SAMPLE_ENTRIES = [
    FAQEntry("How do I place an order?", "Add items to your cart and check out.", "Orders"),
    FAQEntry("What is your return policy?", "Returns are accepted within 30 days.", "Returns"),
    FAQEntry("Do you accept credit card payments?", "Yes, all major cards are accepted.", "Payments"),
]


class TestFAQChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.preprocessor = NLTKTextPreprocessor()

    def _build_chatbot(self, threshold=0.3):
        return FAQChatbot(
            repository=FakeFAQRepository(SAMPLE_ENTRIES),
            preprocessor=self.preprocessor,
            matcher=TfidfCosineMatcher(),
            confidence_threshold=threshold,
        )

    def test_exact_question_returns_full_confidence(self):
        chatbot = self._build_chatbot()
        response = chatbot.get_response("What is your return policy?")
        self.assertEqual(response.confidence, 1.0)
        self.assertFalse(response.is_fallback)
        self.assertEqual(response.answer, "Returns are accepted within 30 days.")

    def test_related_paraphrase_matches_correct_entry(self):
        chatbot = self._build_chatbot()
        response = chatbot.get_response("can I pay with a credit card")
        self.assertFalse(response.is_fallback)
        self.assertEqual(response.matched_question, "Do you accept credit card payments?")

    def test_unrelated_query_triggers_fallback_with_suggestions(self):
        chatbot = self._build_chatbot()
        response = chatbot.get_response("what time does the sun rise on mars")
        self.assertTrue(response.is_fallback)
        self.assertEqual(response.answer, FALLBACK_ANSWER)
        self.assertGreater(len(response.suggestions), 0)

    def test_blank_message_triggers_fallback(self):
        chatbot = self._build_chatbot()
        response = chatbot.get_response("   ")
        self.assertTrue(response.is_fallback)

    def test_starter_questions_respects_count(self):
        chatbot = self._build_chatbot()
        starters = chatbot.starter_questions(count=2)
        self.assertEqual(len(starters), 2)


if __name__ == "__main__":
    unittest.main()
