"""web — InfraGuard Week 3 (SkillMe).

One page that shows quotes and lets a visitor add a new quote
through a form.

How the quotes get to the page: the page itself calls /api/quote —
the browser asks the Nginx gateway, the gateway forwards the call
to quotes-api, and the answer comes back as JSON which the page
displays. If that call fails (the API is down), the page shows a
friendly "quotes are unavailable right now" message and hides the
parts that need the API, instead of breaking.

Adding a quote still goes through this service: the form is posted
here, and this service passes it to quotes-api, which stores it in
the PostgreSQL database. That server-side API address is NOT
hardcoded: it comes from the QUOTES_URL environment variable
(set in docker-compose.yml).

Visitors reach this page through the Nginx gateway (Week 3) — this
service publishes no port of its own. The /health endpoint exists
so Docker can health-check this service, the same way it already
checks quotes-api.
"""
import os

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Default is for running directly on your own machine.
# In Docker, Compose sets QUOTES_URL=http://quotes-api:5000/quote
QUOTES_URL = os.environ.get("QUOTES_URL", "http://127.0.0.1:5000/quote")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/")
def home():
    # The page is a shell: the browser loads the quote itself by
    # calling /api/quote through the gateway (see index.html).
    return render_template("index.html", quote=None, error=None, category="")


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
    return render_template(
        "index.html",
        quote=None,
        error=None,
        category="",
        message=message,
        form_error=form_error,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
