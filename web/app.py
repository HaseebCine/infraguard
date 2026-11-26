"""web — InfraGuard Week 1 (SkillMe).

One page that shows a quote fetched from the quotes-api service.
The API address is NOT hardcoded: it comes from the QUOTES_URL
environment variable (set when the container is run).
If the API cannot be reached, the page shows a friendly message
instead of crashing.
"""
import os

import requests
from flask import Flask, render_template, request

app = Flask(__name__)

# Default is for running directly on your own machine (guide step 4).
# In Docker, run the container with -e QUOTES_URL=http://quotes-api:5000/quote
QUOTES_URL = os.environ.get("QUOTES_URL", "http://127.0.0.1:5000/quote")


@app.route("/")
def home():
    category = request.args.get("category", "").strip().lower()
    url = QUOTES_URL
    if category:
        separator = "&" if "?" in url else "?"
        url = f"{url}{separator}category={category}"
    quote = None
    error = None
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            quote = response.json()
        else:
            error = "Quotes are unavailable right now — please try again."
    except requests.RequestException:
        error = "Quotes are unavailable right now — the quotes service is not reachable."
    return render_template("index.html", quote=quote, error=error, category=category)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
