#!/bin/bash
# Build Skylight Calendar Proxy Docker image

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"

cd "$BACKEND_DIR"

# Check if Dockerfile exists
if [ ! -f "Dockerfile" ]; then
    echo "Error: Dockerfile not found"
    exit 1
fi

echo "Building Skylight Calendar Proxy Docker image..."
echo ""

# Build the image
docker-compose build

echo ""
echo "✓ Build completed successfully!"
echo ""
echo "Start the container with: ./scripts/start.sh"

