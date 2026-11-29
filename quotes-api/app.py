"""quotes-api — InfraGuard Week 2 (SkillMe).

A small service that serves quotes from a PostgreSQL database.
On startup it creates the quotes table (if needed) and fills it
with the starter quotes when the table is empty.

Endpoints:
  GET  /quote                     -> one random quote {"quote", "author", "category"}
  GET  /quote?category=learning   -> one random quote from that category
  POST /quote                     -> add a quote: JSON {"quote", "author", "category"}
  GET  /health                    -> {"status": "ok"}
Runs on 0.0.0.0:5000 so it is reachable from outside its container.
The database address comes from the DATABASE_URL environment variable.
"""
import os
import random
import time

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

app = Flask(__name__)

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://quotes_user:changeme@127.0.0.1:5432/quotes"
)

SEED_QUOTES = [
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


def get_connection():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_db():
    """Create the quotes table and seed it on first run.

    The database container may still be starting when this service
    starts, so the connection is retried for up to about a minute.
    """
    for attempt in range(30):
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS quotes (
                            id SERIAL PRIMARY KEY,
                            quote TEXT NOT NULL,
                            author TEXT NOT NULL,
                            category TEXT NOT NULL
                        )
                        """
                    )
                    cur.execute("SELECT COUNT(*) AS n FROM quotes")
                    if cur.fetchone()["n"] == 0:
                        cur.executemany(
                            "INSERT INTO quotes (quote, author, category) "
                            "VALUES (%(quote)s, %(author)s, %(category)s)",
                            SEED_QUOTES,
                        )
            return
        except psycopg.OperationalError:
            time.sleep(2)
    raise RuntimeError("Could not connect to the database after 30 attempts.")


# Shuffle-bag (from Week 1): quotes are dealt like cards from a shuffled
# deck - every quote is shown once before any quote can repeat. When the
# deck runs out, it is reshuffled.
_decks = {}
_last_shown = {}


def draw_quote(pool, key):
    deck = _decks.get(key)
    if not deck:
        deck = pool[:]
        random.shuffle(deck)
        # Never open a fresh deck with the quote that was just shown.
        if len(deck) > 1 and deck[-1] == _last_shown.get(key):
            deck[-1], deck[0] = deck[0], deck[-1]
        _decks[key] = deck
    quote = deck.pop()
    _last_shown[key] = quote
    return quote


@app.route("/quote")
def quote():
    category = request.args.get("category", "").strip().lower()
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                if category:
                    cur.execute(
                        "SELECT quote, author, category FROM quotes WHERE category = %s",
                        (category,),
                    )
                else:
                    cur.execute("SELECT quote, author, category FROM quotes")
                pool = cur.fetchall()
    except psycopg.OperationalError:
        return jsonify({"error": "The database is unavailable right now."}), 500
    if not pool:
        return jsonify({"error": f"No quotes found for category '{category}'."}), 400
    return jsonify(draw_quote(pool, category or "all"))


@app.route("/quote", methods=["POST"])
def add_quote():
    data = request.get_json(silent=True) or {}
    quote_text = str(data.get("quote", "")).strip()
    author = str(data.get("author", "")).strip()
    category = str(data.get("category", "")).strip().lower() or "life"
    if not quote_text or not author:
        return jsonify({"error": "Both 'quote' and 'author' are required."}), 400
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO quotes (quote, author, category) "
                    "VALUES (%s, %s, %s) RETURNING quote, author, category",
                    (quote_text, author, category),
                )
                created = cur.fetchone()
    except psycopg.OperationalError:
        return jsonify({"error": "The database is unavailable right now."}), 500
    return jsonify(created), 201


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    return jsonify(
        {
            "service": "quotes-api",
            "endpoints": ["GET /quote", "POST /quote", "GET /health"],
        }
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
