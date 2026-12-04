terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  host = "npipe:////.//pipe//docker_engine"
}

# ---------------------------------------------------------------------------
# Network and volume
# ---------------------------------------------------------------------------

resource "docker_network" "infraguard" {
  name = "infraguard"
}

resource "docker_volume" "quotes_data" {
  name = "quotes-data"
}

# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------

resource "docker_image" "postgres" {
  name = "postgres:16"
}

resource "docker_image" "nginx" {
  name = "nginx:alpine"
}

resource "docker_image" "quotes_api" {
  name = var.quotes_api_image
  build {
    context = abspath("${path.module}/../quotes-api")
  }
}

resource "docker_image" "web" {
  name = var.web_image
  build {
    context = abspath("${path.module}/../web")
  }
}

# ---------------------------------------------------------------------------
# Containers
# ---------------------------------------------------------------------------

resource "docker_container" "db" {
  name    = "infraguard-db"
  image   = docker_image.postgres.image_id
  restart = "unless-stopped"

  env = [
    "POSTGRES_USER=quotes_user",
    "POSTGRES_PASSWORD=${var.db_password}",
    "POSTGRES_DB=quotes",
  ]

  volumes {
    volume_name    = docker_volume.quotes_data.name
    container_path = "/var/lib/postgresql/data"
  }

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["db"]
  }

  healthcheck {
    test     = ["CMD-SHELL", "pg_isready -U quotes_user -d quotes"]
    interval = "5s"
    timeout  = "3s"
    retries  = 10
  }
}

resource "docker_container" "quotes_api" {
  name       = "infraguard-quotes-api"
  image      = docker_image.quotes_api.image_id
  restart    = "unless-stopped"
  depends_on = [docker_container.db]

  env = [
    "DATABASE_URL=postgresql://quotes_user:${var.db_password}@db:5432/quotes",
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["quotes-api"]
  }

  healthcheck {
    test         = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"]
    interval     = "10s"
    timeout      = "3s"
    retries      = 5
    start_period = "10s"
  }
}

resource "docker_container" "web" {
  name       = "infraguard-web"
  image      = docker_image.web.image_id
  restart    = "unless-stopped"
  depends_on = [docker_container.quotes_api]

  env = [
    "QUOTES_URL=http://quotes-api:5000/quote",
  ]

  networks_advanced {
    name    = docker_network.infraguard.name
    aliases = ["web"]
  }

  healthcheck {
    test         = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"]
    interval     = "10s"
    timeout      = "3s"
    retries      = 5
    start_period = "10s"
  }
}

resource "docker_container" "nginx" {
  name       = "infraguard-nginx"
  image      = docker_image.nginx.image_id
  restart    = "unless-stopped"
  depends_on = [docker_container.web, docker_container.quotes_api]

  ports {
    internal = 80
    external = var.app_port
  }

  volumes {
    host_path      = abspath("${path.module}/../nginx/nginx.conf")
    container_path = "/etc/nginx/nginx.conf"
    read_only      = true
  }

  networks_advanced {
    name = docker_network.infraguard.name
  }
}
