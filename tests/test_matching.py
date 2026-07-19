import unittest

from chatbot.matching import TfidfCosineMatcher


class TestTfidfCosineMatcher(unittest.TestCase):
    def setUp(self):
        self.matcher = TfidfCosineMatcher()
        self.corpus = [
            "how do i place an order",
            "what is your return policy",
            "how do i track my order",
            "do you accept credit card payment",
        ]
        self.matcher.fit(self.corpus)

    def test_exact_text_scores_highest_similarity(self):
        matches = self.matcher.top_matches("how do i place an order", k=1)
        best_index, best_score = matches[0]
        self.assertEqual(best_index, 0)
        self.assertAlmostEqual(best_score, 1.0, places=4)

    def test_related_query_ranks_relevant_entry_first(self):
        matches = self.matcher.top_matches("track order status", k=1)
        best_index, _ = matches[0]
        self.assertEqual(best_index, 2)

    def test_top_matches_respects_k(self):
        matches = self.matcher.top_matches("order", k=2)
        self.assertEqual(len(matches), 2)

    def test_unrelated_query_scores_low(self):
        matches = self.matcher.top_matches("weather forecast tomorrow", k=1)
        _, score = matches[0]
        self.assertLess(score, 0.3)

    def test_matching_before_fit_raises(self):
        unfit_matcher = TfidfCosineMatcher()
        with self.assertRaises(RuntimeError):
            unfit_matcher.top_matches("anything")

    def test_fitting_empty_corpus_raises(self):
        with self.assertRaises(ValueError):
            TfidfCosineMatcher().fit([])


if __name__ == "__main__":
    unittest.main()
