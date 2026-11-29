# InfraGuard — Microservices Orchestration & Infrastructure as Code

SkillMe DevOps / Cloud Virtual Internship · Week 2 of 4

## What this is

A small quote application built as separate services that work together — the core idea behind microservices. In Week 1 the two services ran in hand-started containers; Week 2 moves everything into **Docker Compose** and adds a real **PostgreSQL database**, so quotes are stored properly and survive restarts.

```
Browser ──► web :8080 ──► quotes-api :5000 ──► db (PostgreSQL)
                                                  │
Adminer :8081 ────────────────────────────────────┘
                          data stored in named volume "quotes-data"
```

- **quotes-api** — serves quotes from the database (`GET /quote`, `POST /quote`, `GET /health`). On first start it creates the `quotes` table and seeds it with 24 starter quotes. Supports a category filter (`/quote?category=motivation`, also `learning` and `life`). Quotes are served in a shuffled order — every quote is shown once before any repeat.
- **web** — one page that fetches a quote from quotes-api and shows it, plus an **Add a quote** form that saves new quotes through the API into the database. The API address comes from the `QUOTES_URL` environment variable — never hardcoded. If the API is down, the page shows a friendly message instead of crashing.
- **db** — PostgreSQL 16. Its data lives in the named volume `quotes-data`, outside the container, so quotes survive `docker compose down` and container rebuilds.
- **adminer** — a small database web UI (stretch goal) for inspecting the `quotes` table in the browser.

## Prerequisites

Docker Desktop installed and running:

```bash
docker --version
docker compose version
```

## Run it (Docker Compose)

From this folder:

```bash
# 1. Set the database password (one time)
#    Copy .env.example to a new file named ".env" and put your own
#    password in it. The real .env is listed in .gitignore and is
#    never committed.

# 2. Build and start everything with one command
docker compose up --build

# 3. Check the services
docker compose ps
```

Open:

- **http://localhost:8080** — the quote page (use the form at the bottom to add your own quote)
- **http://localhost:8081** — Adminer: system **PostgreSQL**, server **db**, username **quotes_user**, database **quotes**, password = the one in your `.env`

Startup order is handled for you: the `db` service has a healthcheck (`pg_isready`), and quotes-api only starts once the database reports **healthy** (`depends_on` with `condition: service_healthy`).

Note: the API has no published port of its own — the web service reaches it by service name (`quotes-api`) inside the Compose network, not by IP address.

## API

| Endpoint | What it does |
|---|---|
| `GET /quote` | One random quote as JSON: `{"quote", "author", "category"}` |
| `GET /quote?category=learning` | One random quote from that category |
| `POST /quote` | Add a quote — JSON body `{"quote": "...", "author": "...", "category": "life"}`; returns the saved quote with status `201`; an empty quote or author returns `400` |
| `GET /health` | `{"status": "ok"}` |

## Data persistence

Quotes are stored in PostgreSQL, and PostgreSQL's data folder is mounted from the named volume `quotes-data`:

```bash
docker compose down    # stops and removes the containers — the data stays in the volume
docker compose up -d   # start again — all quotes are still there
```

(Only `docker compose down -v` deletes the volume and its data.)

## Stop / clean up

```bash
docker compose down
```

## Files

| File | What it does |
|---|---|
| `docker-compose.yml` | All four services, the database healthcheck and the named volume |
| `.env.example` | Template for the local `.env` (database password) — the real `.env` is never committed |
| `quotes-api/app.py` | The quotes API (Flask + psycopg): reads/writes the `quotes` table, seeds it on first run |
| `quotes-api/Dockerfile` | Builds the quotes-api image |
| `quotes-api/requirements.txt` | Flask + psycopg |
| `web/app.py` | The web page (Flask): shows a quote; the form posts new quotes to the API |
| `web/templates/index.html` | The page: quote, category dropdown, add-a-quote form |
| `web/Dockerfile` | Builds the web image |
| `web/requirements.txt` | Flask + requests |

## Progress

- **Week 1** — two services in containers, started by hand with `docker build` / `docker run` on a user-defined network; quotes served from a list inside the API code.
- **Week 2** — everything orchestrated with Docker Compose; quotes moved into PostgreSQL with a named volume; add-a-quote form (`POST /quote`); secrets kept in `.env`; database healthcheck with ordered startup; Adminer added as a fourth service.
