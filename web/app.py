"""web — InfraGuard Week 2 (SkillMe).

One page that shows a quote fetched from the quotes-api service and
lets a visitor add a new quote through a form. New quotes are sent
to the quotes-api service, which stores them in the PostgreSQL
database.

The API address is NOT hardcoded: it comes from the QUOTES_URL
environment variable (set in docker-compose.yml).
If the API cannot be reached, the page shows a friendly message
instead of crashing.
"""
import os

import requests
from flask import Flask, render_template, request

app = Flask(__name__)

# Default is for running directly on your own machine.
# In Docker, Compose sets QUOTES_URL=http://quotes-api:5000/quote
QUOTES_URL = os.environ.get("QUOTES_URL", "http://127.0.0.1:5000/quote")


def fetch_quote(category):
    """Ask the quotes-api for one quote. Returns (quote, error)."""
    url = QUOTES_URL
    if category:
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}category={category}"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json(), None
        return None, "Quotes are unavailable right now — please try again."
    except requests.RequestException:
        return None, "Quotes are unavailable right now — the quotes service is not reachable."


@app.route("/")
def home():
    category = request.args.get("category", "").strip().lower()
    quote, error = fetch_quote(category)
    return render_template("index.html", quote=quote, error=error, category=category)


@app.route("/add", methods=["POST"])
def add():
    payload = {
        "quote": request.form.get("quote", "").strip(),
        "author": request.form.get("author", "").strip(),
        "category": request.form.get("category", "").strip().lower(),
    }
    message = None
    form_error = None
    if not payload["quote"] or not payload["author"]:
        form_error = "Please write both a quote and its author."
    else:
        try:
            response = requests.post(QUOTES_URL, json=payload, timeout=5)
            if response.status_code == 201:
                message = "Your quote was added to the database."
            else:
                try:
                    form_error = response.json().get(
                        "error", "The quote could not be added."
                    )
                except ValueError:
                    form_error = "The quote could not be added."
        except requests.RequestException:
            form_error = "Quotes are unavailable right now — the quotes service is not reachable."
    quote, error = fetch_quote("")
    return render_template(
        "index.html",
        quote=quote,
        error=error,
        category="",
        message=message,
        form_error=form_error,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
