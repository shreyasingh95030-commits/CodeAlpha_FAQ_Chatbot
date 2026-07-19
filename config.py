"""Central configuration for the FAQ chatbot app."""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FAQ_DATA_PATH = os.path.join(BASE_DIR, "data", "faqs.json")

# Minimum cosine similarity score required to trust a match instead of
# falling back to "I'm not sure". Tune this if answers feel too eager
# or too hesitant.
CONFIDENCE_THRESHOLD = 0.3

SUGGESTION_COUNT = 4

HOST = "127.0.0.1"
PORT = 5000
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
