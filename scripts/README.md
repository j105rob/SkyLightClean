# Docker Deployment Scripts

Helper scripts for managing the Skylight Calendar Proxy Docker container.

## Scripts

### `start.sh`
Start the Docker container.

**Usage:**
```bash
./scripts/start.sh
```

**What it does:**
- Checks for required files (.env, config.yaml)
- Validates service account file exists
- Starts the container using docker-compose
- Verifies container started successfully

### `stop.sh`
Stop the Docker container.

**Usage:**
```bash
./scripts/stop.sh
```

**What it does:**
- Stops and removes the container
- Cleans up resources

### `restart.sh`
Restart the Docker container.

**Usage:**
```bash
./scripts/restart.sh
```

**What it does:**
- Restarts the running container
- Useful for applying configuration changes

### `logs.sh`
View container logs.

**Usage:**
```bash
# Show recent logs
./scripts/logs.sh

# Follow logs in real-time
./scripts/logs.sh -f
```

**What it does:**
- Shows last 100 log lines by default
- Use `-f` flag to follow logs in real-time

### `status.sh`
Check container and service status.

**Usage:**
```bash
./scripts/status.sh
```

**What it does:**
- Shows container status
- Checks health endpoint
- Displays health check response

### `build.sh`
Build the Docker image.

**Usage:**
```bash
./scripts/build.sh
```

**What it does:**
- Builds the Docker image using docker-compose
- Useful after code changes or dependency updates

### `shell.sh`
Open a shell in the running container.

**Usage:**
```bash
./scripts/shell.sh
```

**What it does:**
- Opens an interactive shell in the container
- Useful for debugging and inspection

## Quick Start

1. **Configure environment:**
   ```bash
   cd backend
   cp .env.example .env
   # Edit .env with your settings
   cp config.yaml.example config.yaml
   # Edit config.yaml with your sources
   ```

2. **Build the image:**
   ```bash
   ./scripts/build.sh
   ```

3. **Start the container:**
   ```bash
   ./scripts/start.sh
   ```

4. **Check status:**
   ```bash
   ./scripts/status.sh
   ```

5. **View logs:**
   ```bash
   ./scripts/logs.sh -f
   ```

6. **Stop the container:**
   ```bash
   ./scripts/stop.sh
   ```

## Troubleshooting

### Container won't start
- Check `.env` file exists and is configured correctly
- Verify service account key file path is correct
- Check logs: `./scripts/logs.sh`

### Service not responding
- Check container is running: `docker-compose ps`
- Check health endpoint: `./scripts/status.sh`
- View logs for errors: `./scripts/logs.sh`

### Configuration changes not applied
- Restart container: `./scripts/restart.sh`
- Or rebuild and restart: `./scripts/build.sh && ./scripts/start.sh`

## Notes

- All scripts must be run from the project root directory
- Scripts automatically navigate to the `backend/` directory
- Scripts include error checking and helpful messages
- Make sure Docker and docker-compose are installed

