"""Flask entry point.

Routes are intentionally thin — they translate HTTP <-> the chatbot
engine and nothing else. All matching/business logic lives in the
`chatbot` package so it stays testable without a running server.
"""

from flask import Flask, jsonify, render_template, request

import config
from chatbot.engine import FAQChatbot
from chatbot.matching import TfidfCosineMatcher
from chatbot.preprocessing import NLTKTextPreprocessor
from chatbot.repository import JSONFAQRepository

app = Flask(__name__)

chatbot = FAQChatbot(
    repository=JSONFAQRepository(config.FAQ_DATA_PATH),
    preprocessor=NLTKTextPreprocessor(),
    matcher=TfidfCosineMatcher(),
    confidence_threshold=config.CONFIDENCE_THRESHOLD,
    suggestion_count=config.SUGGESTION_COUNT,
)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/starter-questions")
def starter_questions():
    return jsonify({"questions": chatbot.starter_questions(config.SUGGESTION_COUNT)})


@app.route("/api/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    message = (payload.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Message is required."}), 400

    response = chatbot.get_response(message)
    return jsonify(
        {
            "answer": response.answer,
            "confidence": round(response.confidence, 3),
            "matched_question": response.matched_question,
            "is_fallback": response.is_fallback,
            "suggestions": response.suggestions,
        }
    )


if __name__ == "__main__":
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
