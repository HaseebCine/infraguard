# InfraGuard — Microservices Orchestration & Infrastructure as Code

SkillMe DevOps / Cloud Virtual Internship · Week 4 of 4 (final)

## What this is

A small quote application built as separate services that work together — the core idea behind microservices. Over four weeks the same system was run three different ways: started **by hand** (Week 1), orchestrated with **Docker Compose** (Weeks 2–3, adding a PostgreSQL database and an Nginx gateway), and finally described **as code with Terraform** (Week 4) — the whole stack, network, volume, images and containers, created and removed by a tool that reads the code in `infra/`.

![InfraGuard architecture](architecture.png)

- **nginx** — the gateway and single entry point. It listens on the only published port (**8080**) and forwards each request by path: `/` goes to the web service, `/api/` goes to quotes-api (the `/api` prefix is stripped on the way in, so `/api/quote` reaches the API as `/quote`). Its rules live in `nginx/nginx.conf`.
- **web** — one page plus an **Add a quote** form. The page loads its quotes the way any client does: it calls **`/api/quote` through the gateway** and displays the JSON it gets back (with a timeout, so a slow API can never freeze the page). The form is posted to this service, which passes the new quote to quotes-api for saving in the database — that server-side API address comes from the `QUOTES_URL` environment variable, never hardcoded. If the API is down, the page shows a friendly message and hides the parts that need the API, instead of breaking. It publishes **no port of its own** — it is only reachable through the gateway.
- **quotes-api** — serves quotes from the database (`GET /quote`, `POST /quote`, `GET /health`). On first start it creates the `quotes` table and seeds it with 24 starter quotes. Supports a category filter (`/quote?category=motivation`, also `learning` and `life`). Quotes are served in a shuffled order — every quote is shown once before any repeat. Invalid input returns a clear JSON error (`400`), and database problems return a JSON `500` with a message. It also publishes **no port of its own**.
- **db** — PostgreSQL 16. Its data lives in the named volume `quotes-data`, outside the container, so quotes survive container rebuilds.

**Self-recovery:** the app services run with `restart: unless-stopped` and `/health`-based healthchecks, and the database has its `pg_isready` healthcheck — so Docker always knows whether each service is actually working and restarts a crashed service on its own.

## Prerequisites

Docker Desktop installed and running. For the Terraform way, Terraform installed as well:

```bash
docker --version
terraform version
```

## Run it (Terraform)

The whole stack is described as code in the `infra/` folder. From that folder:

```bash
cd infra

# 1. One-time preparation: downloads the Docker provider
terraform init

# 2. See what Terraform would do — always read the plan first
terraform plan

# 3. Create everything (you will be asked for the database password —
#    use the same one as in the project's .env file; it is never
#    written into the code)
terraform apply
```

When apply finishes it prints the address:

```
Outputs:

app_url = "http://localhost:8080"
```

Open **http://localhost:8080** — the quote page (use the form at the bottom to add your own quote). **http://localhost:8080/api/quote** shows the API's raw JSON through the gateway.

Remove everything Terraform created (network, containers, images **and** the volume — the database starts empty again on the next apply, and quotes-api re-seeds its 24 starter quotes):

```bash
terraform destroy
```

The settings that change between machines live in `infra/variables.tf` (the published port and the image tags), and the app address is printed by the output in `infra/outputs.tf`.

## Run it (Docker Compose)

The same stack can also be run with Compose. From the project root:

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

Open the same address: **http://localhost:8080**. (Run only one of the two ways at a time — both publish port 8080.)

## When the API goes down

The system is built to fail gracefully. With the Compose stack running:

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

(The page's quote loading uses the gateway endpoints above. Inside the network the same endpoints also exist directly on quotes-api — the `web` service uses that direct address only to pass new quotes from its form to the API. The `/api` prefix exists only at the gateway.)

## Data persistence

Quotes are stored in PostgreSQL, and PostgreSQL's data folder is mounted from the named volume `quotes-data`:

```bash
docker compose down    # stops and removes the containers — the data stays in the volume
docker compose up -d   # start again — all quotes are still there
```

(Only `docker compose down -v` deletes the volume and its data. Under Terraform, `terraform destroy` removes the volume as well, because Terraform removes everything it created.)

## Files

| File | What it does |
|---|---|
| `infra/main.tf` | The Terraform description of the whole stack: Docker provider, network, volume, images and all four containers |
| `infra/variables.tf` | Settings that can change: published port, image tags, and the database password (sensitive, asked at apply time) |
| `infra/outputs.tf` | Prints the app URL after apply |
| `docker-compose.yml` | The same stack as a Compose file: all four services, healthchecks, restart policies and the named volume |
| `nginx/nginx.conf` | The gateway rules: `/` → web, `/api/` → quotes-api |
| `.env.example` | Template for the local `.env` (database password) — the real `.env` is never committed |
| `architecture.png` | The architecture diagram above |
| `.github/workflows/terraform.yml` | On every push: checks the Terraform formatting and validates the configuration |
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
- **Week 4** — the whole stack described as code with Terraform in `infra/`: the network, the volume, both built images and all four containers, with the port and image tags as variables, the database password asked at apply time (never written into the code), and the app URL printed as an output. `terraform destroy` removes everything and `terraform apply` recreates it from scratch. A GitHub Actions workflow checks the Terraform files on every push.

## What I learned

- **Containers are started, not installed.** An image is a fixed recipe, a container is one running instance of it — and a service is only reachable when the network, the name it is called by, and its port are all set up on purpose.
- **Hand-started setups do not scale.** Week 1's manual `docker run` commands worked, but one forgotten flag changed the result. Compose (Week 2) wrote the setup down once; Terraform (Week 4) went one step further and made the tool responsible for reaching — and removing — exactly what the code describes.
- **Data must live outside containers.** The database only became real when its files moved into a named volume; a container can be deleted at any time, and nothing important may live only inside it.
- **Health is more than "running".** A container can be up and still useless. Healthchecks, restart policies and short gateway timeouts are what make the system notice a failure, say so honestly to the visitor, and recover on its own.
- **Secrets are not code.** The database password belongs in an environment variable or a prompt at apply time — never in a file that gets committed.
- **Read the plan before you apply it.** Infrastructure tools will do exactly what the code says, including deleting things; the plan is the one chance to check before it happens.
