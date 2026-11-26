"""quotes-api — InfraGuard Week 1 (SkillMe).

One tiny service: it returns one random quote as JSON.
Endpoints:
  GET /quote            -> {"quote": ..., "author": ..., "category": ...}
  GET /quote?category=motivation  -> a random quote from that category only
  GET /health           -> {"status": "ok"}
Runs on 0.0.0.0:5000 so it is reachable from outside its container.
"""
import random

from flask import Flask, jsonify, request

app = Flask(__name__)

QUOTES = [
    {"quote": "The best way to predict the future is to create it.", "author": "Abraham Lincoln", "category": "motivation"},
    {"quote": "It always seems impossible until it's done.", "author": "Nelson Mandela", "category": "motivation"},
    {"quote": "Success is not final, failure is not fatal: it is the courage to continue that counts.", "author": "Winston Churchill", "category": "motivation"},
    {"quote": "The only way to do great work is to love what you do.", "author": "Steve Jobs", "category": "motivation"},
    {"quote": "Whether you think you can or you think you can't, you're right.", "author": "Henry Ford", "category": "motivation"},
    {"quote": "Don't watch the clock; do what it does - keep going.", "author": "Sam Levenson", "category": "motivation"},
    {"quote": "Everything you've ever wanted is on the other side of fear.", "author": "George Addair", "category": "motivation"},
    {"quote": "Hardships often prepare ordinary people for an extraordinary destiny.", "author": "C.S. Lewis", "category": "motivation"},
    {"quote": "Learning never exhausts the mind.", "author": "Leonardo da Vinci", "category": "learning"},
    {"quote": "The expert in anything was once a beginner.", "author": "Helen Hayes", "category": "learning"},
    {"quote": "An investment in knowledge pays the best interest.", "author": "Benjamin Franklin", "category": "learning"},
    {"quote": "Education is the most powerful weapon which you can use to change the world.", "author": "Nelson Mandela", "category": "learning"},
    {"quote": "The beautiful thing about learning is that nobody can take it away from you.", "author": "B.B. King", "category": "learning"},
    {"quote": "Tell me and I forget. Teach me and I remember. Involve me and I learn.", "author": "Benjamin Franklin", "category": "learning"},
    {"quote": "Anyone who stops learning is old, whether at twenty or eighty.", "author": "Henry Ford", "category": "learning"},
    {"quote": "Develop a passion for learning. If you do, you will never cease to grow.", "author": "Anthony J. D'Angelo", "category": "learning"},
    {"quote": "Life is what happens when you're busy making other plans.", "author": "John Lennon", "category": "life"},
    {"quote": "The purpose of our lives is to be happy.", "author": "Dalai Lama", "category": "life"},
    {"quote": "In the middle of difficulty lies opportunity.", "author": "Albert Einstein", "category": "life"},
    {"quote": "Life is really simple, but we insist on making it complicated.", "author": "Confucius", "category": "life"},
    {"quote": "The unexamined life is not worth living.", "author": "Socrates", "category": "life"},
    {"quote": "Life is a succession of lessons which must be lived to be understood.", "author": "Ralph Waldo Emerson", "category": "life"},
    {"quote": "Do not dwell in the past, do not dream of the future, concentrate the mind on the present moment.", "author": "Buddha", "category": "life"},
    {"quote": "Life shrinks or expands in proportion to one's courage.", "author": "Anais Nin", "category": "life"},
]

CATEGORIES = sorted({q["category"] for q in QUOTES})


# Shuffle-bag: quotes are dealt like cards from a shuffled deck - every
# quote is shown once before any quote can repeat. When the deck runs
# out, it is reshuffled. One deck per category (and one for "all").
_decks = {}
_last_shown = {}


def draw_quote(pool, key):
    deck = _decks.get(key)
    if not deck:
        deck = pool[:]
        random.shuffle(deck)
        # Never open a fresh deck with the quote that was just shown -
        # no two same quotes back to back, even across reshuffles.
        if len(deck) > 1 and deck[-1] == _last_shown.get(key):
            deck[-1], deck[0] = deck[0], deck[-1]
        _decks[key] = deck
    quote = deck.pop()
    _last_shown[key] = quote
    return quote


@app.route("/quote")
def quote():
    category = request.args.get("category", "").strip().lower()
    pool = [q for q in QUOTES if q["category"] == category] if category else QUOTES
    if not pool:
        return jsonify({"error": f"No quotes found for category '{category}'."}), 400
    return jsonify(draw_quote(pool, category or "all"))


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    return jsonify({"service": "quotes-api", "endpoints": ["/quote", "/health"], "categories": CATEGORIES})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
