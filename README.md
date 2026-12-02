# InfraGuard — Microservices Orchestration & Infrastructure as Code

SkillMe DevOps / Cloud Virtual Internship · Week 3 of 4

## What this is

A small quote application built as separate services that work together — the core idea behind microservices. Week 1 ran two services in hand-started containers; Week 2 moved everything into **Docker Compose** with a real **PostgreSQL database**. Week 3 puts an **Nginx gateway** in front of everything, so the whole app is reached through **one single address**, and the system behaves sensibly when a service goes down.

```
                          ┌── / ──────► web :8000 ──► quotes-api :5000 ──► db (PostgreSQL)
Browser ──► nginx :8080 ──┤
                          └── /api/ ──► quotes-api :5000
                                       data stored in named volume "quotes-data"
```

- **nginx** — the gateway and single entry point. It listens on the only published port (**8080**) and forwards each request by path: `/` goes to the web service, `/api/` goes to quotes-api (the `/api` prefix is stripped on the way in, so `/api/quote` reaches the API as `/quote`). Its rules live in `nginx/nginx.conf`.
- **web** — one page plus an **Add a quote** form. The page loads its quotes the way any client does: it calls **`/api/quote` through the gateway** and displays the JSON it gets back (with a timeout, so a slow API can never freeze the page). The form is posted to this service, which passes the new quote to quotes-api for saving in the database — that server-side API address comes from the `QUOTES_URL` environment variable, never hardcoded. If the API is down, the page shows a friendly message and hides the parts that need the API, instead of breaking. It publishes **no port of its own** — it is only reachable through the gateway.
- **quotes-api** — serves quotes from the database (`GET /quote`, `POST /quote`, `GET /health`). On first start it creates the `quotes` table and seeds it with 24 starter quotes. Supports a category filter (`/quote?category=motivation`, also `learning` and `life`). Quotes are served in a shuffled order — every quote is shown once before any repeat. Invalid input returns a clear JSON error (`400`), and database problems return a JSON `500` with a message. It also publishes **no port of its own**.
- **db** — PostgreSQL 16. Its data lives in the named volume `quotes-data`, outside the container, so quotes survive `docker compose down` and container rebuilds.

**Self-recovery:** `web` and `quotes-api` run with `restart: unless-stopped` and a `/health`-based healthcheck, and the database has its `pg_isready` healthcheck — so Docker always knows whether each service is actually working, restarts a crashed service on its own, and Nginx only starts once both app services report **healthy**.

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

# 3. Check the services (watch the health status)
docker compose ps
```

Open:

- **http://localhost:8080** — the quote page (use the form at the bottom to add your own quote)
- **http://localhost:8080/api/quote** — the API's raw JSON, through the gateway

That is the only address there is: `web` (8000) and `quotes-api` (5000) publish no ports, so the browser cannot reach them directly — everything goes through Nginx.

## When the API goes down

The system is built to fail gracefully:

```bash
docker compose stop quotes-api   # now refresh http://localhost:8080
```

The page shows **"Quotes are unavailable right now"** instead of an error page: its `/api/quote` call fails, so it displays the friendly message and hides the quote controls and the add-quote form — nothing on the page pretends to work while the API is down. The gateway's own timeouts are short (2s to connect, 5s to read), so a stopped API fails fast and the message appears within a couple of seconds, not after a long hang. Start the API again, refresh, and the page returns to normal:

```bash
docker compose start quotes-api
```

## API (through the gateway)

| Endpoint | What it does |
|---|---|
| `GET /api/quote` | One random quote as JSON: `{"quote", "author", "category"}` |
| `GET /api/quote?category=learning` | One random quote from that category (an unknown category returns a JSON `400`) |
| `POST /api/quote` | Add a quote — JSON body `{"quote": "...", "author": "...", "category": "life"}`; returns the saved quote with status `201`; an empty quote or author returns `400` |
| `GET /api/health` | `{"status": "ok"}` |

(The page's quote loading uses the gateway endpoints above. Inside the Compose network the same endpoints also exist directly on quotes-api — the `web` service uses that direct address only to pass new quotes from its form to the API. The `/api` prefix exists only at the gateway.)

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
| `docker-compose.yml` | All four services, healthchecks, restart policies and the named volume |
| `nginx/nginx.conf` | The gateway rules: `/` → web, `/api/` → quotes-api |
| `.env.example` | Template for the local `.env` (database password) — the real `.env` is never committed |
| `quotes-api/app.py` | The quotes API (Flask + psycopg): reads/writes the `quotes` table, seeds it on first run |
| `quotes-api/Dockerfile` | Builds the quotes-api image |
| `quotes-api/requirements.txt` | Flask + psycopg |
| `web/app.py` | The web service (Flask): serves the page; the form posts new quotes to the API |
| `web/templates/index.html` | The page: loads quotes by calling `/api/quote`, category dropdown, add-a-quote form, friendly failure message |
| `web/Dockerfile` | Builds the web image |
| `web/requirements.txt` | Flask + requests |

## Progress

- **Week 1** — two services in containers, started by hand with `docker build` / `docker run` on a user-defined network; quotes served from a list inside the API code.
- **Week 2** — everything orchestrated with Docker Compose; quotes moved into PostgreSQL with a named volume; add-a-quote form (`POST /quote`); secrets kept in `.env`; database healthcheck with ordered startup; Adminer added as a fourth service.
- **Week 3** — Nginx gateway as the single entry point (only port 8080 published; app services reachable only through it); the page loads its quotes by calling `/api/quote` through the gateway; `restart: unless-stopped` and `/health` healthchecks on both app services, with Nginx waiting for them to be healthy; graceful failure handling — a friendly message when the API is down and clear JSON errors from the API. (Adminer was removed again so the gateway is the only way in.)
