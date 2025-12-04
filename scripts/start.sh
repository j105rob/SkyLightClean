#!/bin/bash
# Start Skylight Calendar Proxy Docker container

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"

cd "$BACKEND_DIR"

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Error: .env file not found in $BACKEND_DIR"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Check if config.yaml exists
if [ ! -f "config.yaml" ]; then
    echo "Warning: config.yaml not found in $BACKEND_DIR"
    echo "Creating from config.yaml.example..."
    cp config.yaml.example config.yaml
    echo "Please edit config.yaml with your settings."
fi

# Check if service account key file exists
SERVICE_ACCOUNT_FILE=$(grep GOOGLE_SERVICE_ACCOUNT_FILE .env | cut -d '=' -f2 | tr -d '"' | tr -d "'" | xargs)
if [ -z "$SERVICE_ACCOUNT_FILE" ]; then
    echo "Error: GOOGLE_SERVICE_ACCOUNT_FILE not set in .env"
    exit 1
fi

# Handle relative paths (relative to backend directory)
if [[ ! "$SERVICE_ACCOUNT_FILE" = /* ]]; then
    SERVICE_ACCOUNT_FILE="$BACKEND_DIR/$SERVICE_ACCOUNT_FILE"
fi

if [ ! -f "$SERVICE_ACCOUNT_FILE" ]; then
    echo "Error: Service account file not found: $SERVICE_ACCOUNT_FILE"
    echo "Please update GOOGLE_SERVICE_ACCOUNT_FILE in .env"
    exit 1
fi

# Check if docker-compose.yml exists
if [ ! -f "docker-compose.yml" ]; then
    echo "Error: docker-compose.yml not found"
    exit 1
fi

echo "Starting Skylight Calendar Proxy..."
echo ""

# Start the container
docker-compose up -d

# Wait a moment for container to start
sleep 2

# Check if container is running
if docker-compose ps | grep -q "Up"; then
    echo "✓ Container started successfully!"
    echo ""
    echo "Access the web UI at: http://localhost:8000"
    echo "View logs with: ./scripts/logs.sh"
    echo "Stop with: ./scripts/stop.sh"
else
    echo "✗ Container failed to start. Check logs with: ./scripts/logs.sh"
    exit 1
fi

