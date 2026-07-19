# ShopBot Assistant — FAQ Chatbot

An FAQ chatbot for an e-commerce store, built for **CodeAlpha Task 2 (Artificial Intelligence Internship)**.
It answers questions about orders, shipping, returns, payments, accounts, products, discounts, and support
by matching the user's message against a curated FAQ dataset using classic NLP techniques.

## How it works

1. **Preprocessing** — user input and FAQ questions are lowercased, stripped of punctuation, tokenized,
   stopword-filtered, and lemmatized using **NLTK**.
2. **Matching** — cleaned questions are vectorized with **TF-IDF** (scikit-learn) and compared to the
   user's message using **cosine similarity**.
3. **Decision logic**:
   - If the cleaned message matches a FAQ question exactly, that answer is returned with 100% confidence.
   - Otherwise, the highest-scoring FAQ entry is returned **only if** its similarity score clears a
     confidence threshold.
   - If nothing clears the threshold, the bot admits it isn't sure and offers a few suggested questions
     instead of guessing.

This keeps the bot from confidently returning a wrong answer — when it isn't sure, it says so.

## Project structure

```
app.py                  Flask entry point / API routes (thin controllers)
config.py               Paths, similarity threshold, host/port settings
data/faqs.json          FAQ dataset (question, answer, category)
chatbot/
  models.py             FAQEntry / ChatResponse data structures
  preprocessing.py       TextPreprocessor abstraction + NLTK implementation
  repository.py          FAQRepository abstraction + JSON-backed implementation
  matching.py            MatchingStrategy abstraction + TF-IDF/cosine implementation
  engine.py              FAQChatbot — orchestrates the pieces above
templates/index.html     Chat UI markup
static/css/style.css     Chat UI styling (light/dark aware, responsive)
static/js/script.js      Chat UI behavior (fetch calls, typing indicator, chips)
tests/                   Unit tests for preprocessing, matching, and the engine
```

The `chatbot` package is deliberately split by responsibility (SOLID): the engine depends only on
abstract interfaces (`FAQRepository`, `TextPreprocessor`, `MatchingStrategy`), so any of them can be
swapped out — e.g. a different matching algorithm, or a database-backed FAQ source — without touching
the others.

## Setup

Requires Python 3.9+.

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The first run downloads a few small NLTK corpora (stopwords, wordnet, punkt) automatically — this needs
an internet connection once, after that it's cached locally.

## Run

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Run tests

```bash
python -m unittest discover tests
```

## Customizing the FAQ data

Edit `data/faqs.json` — each entry is `{"category": "...", "question": "...", "answer": "..."}`.
No code changes are needed; the app reloads the file on each start.

If answers feel too eager or too hesitant, tune `CONFIDENCE_THRESHOLD` in `config.py`.
