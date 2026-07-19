import unittest

from chatbot.preprocessing import NLTKTextPreprocessor


class TestNLTKTextPreprocessor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.preprocessor = NLTKTextPreprocessor()

    def test_lowercases_and_strips_punctuation(self):
        result = self.preprocessor.preprocess("How do I place an ORDER?!")
        self.assertNotIn("?", result)
        self.assertEqual(result, result.lower())

    def test_removes_common_stopwords(self):
        result = self.preprocessor.preprocess("What is the return policy?")
        tokens = result.split()
        self.assertNotIn("is", tokens)
        self.assertNotIn("the", tokens)

    def test_lemmatizes_plurals(self):
        result = self.preprocessor.preprocess("orders")
        self.assertIn("order", result.split())

    def test_empty_input_returns_empty_string(self):
        self.assertEqual(self.preprocessor.preprocess(""), "")

    def test_gibberish_still_returns_a_string(self):
        result = self.preprocessor.preprocess("asdkj qwoiej 12345 !!!")
        self.assertIsInstance(result, str)


if __name__ == "__main__":
    unittest.main()
