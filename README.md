# InfraGuard — Week 1: Two Small Services in Containers

SkillMe DevOps / Cloud Virtual Internship · InfraGuard: Microservices Orchestration & Infrastructure as Code · Week 1 of 4 (Beginner, ~2–3 hrs)

## What this is

Two tiny services that work together — the core idea behind microservices:

```
Browser ──► web (port 8080) ──► quotes-api (port 5000)
              │                    │
              │  QUOTES_URL env var│  GET /quote  ·  GET /health
              │  http://quotes-api:5000/quote
              └────── Docker network "infraguard" ──────┘
```

- **quotes-api** — returns one random quote as JSON (`GET /quote`, `GET /health`). Optional filter: `/quote?category=motivation` (stretch goal — also `learning` and `life`).
- **web** — one page that fetches a quote from quotes-api and shows it. The API address comes from the `QUOTES_URL` environment variable — never hardcoded. If the API is down, it shows a friendly message instead of crashing.

## First — check Docker is installed

```bash
docker --version
docker run hello-world
```

If `docker` is not found, install **Docker Desktop** first (one-time setup). On a low-spec laptop the guide also allows GitHub Codespaces instead.

## Run it (Docker — the Week 1 way)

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
curl http://localhost:5000/health   # (only if you also published the API port — see note below)
```

Open **http://localhost:8080** in the browser — a quote should appear, fetched from the quotes-api container.

Note: the `web` container is the only one with a published port (`-p 8080:8000`). The API is reached by container **name** (`quotes-api`) inside the network, not by IP — that is the guide's "Done when" check.

## Run it without Docker first (guide step 4 — quick check)

```bash
# Terminal 1
pip install -r quotes-api/requirements.txt
python quotes-api/app.py        # listens on http://127.0.0.1:5000

# Terminal 2
pip install -r web/requirements.txt
python web/app.py               # listens on http://127.0.0.1:8000
```

Then open http://127.0.0.1:8000. (The web service defaults to `http://127.0.0.1:5000/quote` when `QUOTES_URL` is not set, so the local run works with no extra setup.)

## Done when (guide's checklist)

- [x] Both images build without errors
- [x] Opening the web page shows a quote that came from the quotes-api container
- [x] The web service finds the API by container name, not by IP address
- [x] The API URL comes from an environment variable, not hardcoded

## Stop / clean up

```bash
docker stop web quotes-api
docker rm web quotes-api
docker network rm infraguard
```

## Push to GitHub (submission step 1)

```bash
git init
git add .
git commit -m "InfraGuard Week 1: two services in containers"
git branch -M main
git remote add origin https://github.com/<your-username>/infraguard.git
git push -u origin main
```

(Replace `<your-username>` with your GitHub username and create the empty `infraguard` repo on GitHub first.)

## Submission (steps 2–3)

1. LinkedIn post: 30–60 second demo video **or** 2–3 screenshots, tag **@SkillMe** (pick the official page from the dropdown). The guide's ready caption is in `WEEK1-SUBMISSION.md`.
2. Copy the post URL and submit it on the SkillMe student dashboard: skill-me-intern.in/dashboard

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
| `WEEK1-EXPLAINED.md` | Plain-English + Roman Urdu explanation of every file, so you can defend it in review |
| `WEEK1-SUBMISSION.md` | LinkedIn caption (from the guide) + submission checklist |
