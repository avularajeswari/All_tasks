
#!/bin/bash

set -Eeuo pipefail

echo "Starting RAG Enterprise deployment..."

# Find repository root
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"

cd "$REPO_DIR"

echo "Pulling latest code from GitHub..."
git checkout feature/production
git pull --ff-only origin feature/production

cd "$SCRIPT_DIR"

echo "Validating Docker Compose..."
docker compose config -q

echo "Building Docker images..."
docker compose build

echo "Starting application services..."
docker compose up -d

echo "Waiting for API health..."

for i in {1..60}; do
    if curl -fsS http://localhost:8000/health >/dev/null; then
        echo "SUCCESS: RAG Enterprise API is healthy!"
        docker compose ps
        exit 0
    fi

    echo "Waiting for API... ($i/60)"
    sleep 5
done

echo "ERROR: API health check failed."
docker compose ps
docker compose logs --tail=100 api
exit 1
