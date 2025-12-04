#!/bin/bash
# Check status of Skylight Calendar Proxy Docker container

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

echo "Skylight Calendar Proxy Status:"
echo "================================"
echo ""

# Show container status
docker-compose ps

echo ""
echo "Health Check:"
echo "============="

# Try to hit health endpoint
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✓ Service is responding"
    curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8000/health
else
    echo "✗ Service is not responding"
    echo "  Check if container is running: docker-compose ps"
fi

