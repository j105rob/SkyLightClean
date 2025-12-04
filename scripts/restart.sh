#!/bin/bash
# Restart Skylight Calendar Proxy Docker container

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

echo "Restarting Skylight Calendar Proxy..."

# Restart the container
docker-compose restart

echo "✓ Container restarted successfully!"
echo ""
echo "Access the web UI at: http://localhost:8000"
echo "View logs with: ./scripts/logs.sh"

