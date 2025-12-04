#!/bin/bash
# View logs from Skylight Calendar Proxy Docker container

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

# Check for follow flag
if [ "$1" == "-f" ] || [ "$1" == "--follow" ]; then
    echo "Following logs (Ctrl+C to exit)..."
    docker-compose logs -f
else
    echo "Showing recent logs..."
    docker-compose logs --tail=100
    echo ""
    echo "To follow logs in real-time, use: ./scripts/logs.sh -f"
fi

