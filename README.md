# InfraGuard — Week 1: Two Small Services in Containers

SkillMe DevOps / Cloud Virtual Internship · InfraGuard: Microservices Orchestration & Infrastructure as Code · Week 1 of 4

## What this is

Two tiny services that work together — the core idea behind microservices:

```
Browser ──► web (port 8080) ──► quotes-api (port 5000)
              │                    │
              │  QUOTES_URL env var│  GET /quote  ·  GET /health
              │  http://quotes-api:5000/quote
              └────── Docker network "infraguard" ──────┘
```

- **quotes-api** — returns a quote as JSON (`GET /quote`, `GET /health`). Supports a category filter: `/quote?category=motivation` (also `learning` and `life`). Quotes are served in a shuffled order — every quote is shown once before any repeat.
- **web** — one page that fetches a quote from quotes-api and shows it. The API address comes from the `QUOTES_URL` environment variable — never hardcoded. If the API is down, the page shows a friendly message instead of crashing.

## Prerequisites

Docker Desktop installed and running:

```bash
docker --version
docker run hello-world
```

## Run it (Docker)

From this folder:

```bash
# 1. Create the network (once)
docker network create infraguard

# 2. Build both images
docker build -t quotes-api ./quotes-api
docker build -t infraguard-web ./web

# 3. Run both containers on the network
docker run -d --name quotes-api --network infraguard quotes-api
docker run -d --name web --network infraguard -e QUOTES_URL=http://quotes-api:5000/quote -p 8080:8000 infraguard-web

# 4. Check they are up
docker ps
```

Open **http://localhost:8080** in the browser — a quote should appear, fetched from the quotes-api container.

Note: the `web` container is the only one with a published port (`-p 8080:8000`). The API is reached by container **name** (`quotes-api`) inside the network, not by IP address.

## Run it without Docker (local check)

```bash
# Terminal 1
pip install -r quotes-api/requirements.txt
python quotes-api/app.py        # listens on http://127.0.0.1:5000

# Terminal 2
pip install -r web/requirements.txt
python web/app.py               # listens on http://127.0.0.1:8000
```

Then open http://127.0.0.1:8000. (The web service defaults to `http://127.0.0.1:5000/quote` when `QUOTES_URL` is not set, so the local run works with no extra setup.)

## Stop / clean up

```bash
docker stop web quotes-api
docker rm web quotes-api
docker network rm infraguard
```

## Files

| File | What it does |
|---|---|
| `quotes-api/app.py` | The quotes API (Flask): `/quote`, `/health` |
| `quotes-api/Dockerfile` | Builds the quotes-api image |
| `quotes-api/requirements.txt` | Flask |
| `web/app.py` | The web page (Flask): fetches the quote via `QUOTES_URL` |
| `web/templates/index.html` | The one page: quote, author, category dropdown |
| `web/Dockerfile` | Builds the web image |
| `web/requirements.txt` | Flask + requests |
