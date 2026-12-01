#!/usr/bin/env bash
set -euo pipefail

SHA="${1:?Missing git SHA}"
IMAGE="ghcr.io/<your-github-username>/<your-repo>:${SHA}"
CONTAINER="flask-api"

docker pull "$IMAGE"
docker stop "$CONTAINER" || true
docker rm "$CONTAINER" || true
docker run -d --name "$CONTAINER" -p 8000:8000 --restart unless-stopped "$IMAGE"

# Kiểm tra readiness sau deploy
sleep 3
curl -fsS http://localhost:8000/healthz || {
  echo "Health check failed!"
  exit 1
}