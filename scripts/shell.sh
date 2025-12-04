#!/bin/bash
# Open a shell in the running Skylight Calendar Proxy container

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"

cd "$BACKEND_DIR"

# Check if docker-compose.yml exists
if [ ! -f "docker-compose.yml" ]; then
    echo "Error: docker-compose.yml not found"
    exit 1
fi

# Check if container is running
if ! docker-compose ps | grep -q "Up"; then
    echo "Error: Container is not running"
    echo "Start it with: ./scripts/start.sh"
    exit 1
fi

echo "Opening shell in container..."
echo ""

# Open shell in container
docker-compose exec skylight-proxy /bin/bash || docker-compose exec skylight-proxy /bin/sh

