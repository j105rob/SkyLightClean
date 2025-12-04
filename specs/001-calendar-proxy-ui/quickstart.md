# Quickstart: Skylight Calendar Proxy

**Feature**: 001-calendar-proxy-ui  
**Date**: 2025-12-04

## Prerequisites

- Python 3.11+
- Docker and docker-compose (optional, for containerized deployment)
- Google Cloud Project with Calendar API enabled
- Google Service Account with Calendar API access
- Target Google Calendar created (e.g., "SkylightClean")

## Setup Steps

### 1. Google Cloud Setup

1. Create a Google Cloud Project (or use existing)
2. Enable Google Calendar API
3. Create a Service Account:
   - Go to IAM & Admin → Service Accounts
   - Create service account (e.g., "skylight-proxy")
   - Download JSON key file
4. Share calendars with service account:
   - Open each source calendar in Google Calendar
   - Settings → Share with specific people
   - Add service account email (from JSON key file)
   - Grant "See all event details" permission
5. Share target calendar with service account:
   - Grant "Make changes to events" permission

### 2. Local Development Setup

```bash
# Clone repository
git clone <repo-url>
cd SkyLightClean

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your configuration:
# GOOGLE_SERVICE_ACCOUNT_FILE=/path/to/service-account-key.json
# TARGET_CALENDAR_ID=your-target-calendar-id@group.calendar.google.com
# DEFAULT_TIMEZONE=America/New_York

# Copy config template
cp config.yaml.example config.yaml

# Edit config.yaml with your sources (see Configuration section)
```

### 3. Configuration

Edit `config.yaml`:

```yaml
timezone: "America/New_York"
target_calendar_id: "your-target-calendar-id@group.calendar.google.com"
window_days_past: 7
window_days_future: 90
sync_interval_seconds: 600  # 10 minutes, 0 = disabled

sources:
  - id: "google_primary"
    type: "google_calendar"
    calendar_id: "primary"
    display_name: "Primary Calendar"
    enabled: true
    prefix_summary: ""
    tags: []

  - id: "ics_teamsnap"
    type: "ics"
    url: "https://teamsnap.com/ical/team/1234567/abcdef123456"
    display_name: "U10 Lacrosse"
    enabled: true
    prefix_summary: "[LAX] "
    tags: ["sports", "kid1"]
```

### 4. Run Service

```bash
# Start FastAPI server
cd backend
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# Or using Docker
docker-compose up
```

### 5. Access Web UI

Open browser to: `http://localhost:8000`

- Dashboard: `http://localhost:8000/`
- Sources list: `http://localhost:8000/sources`
- API docs: `http://localhost:8000/docs`

### 6. First Sync

1. Configure at least one source in UI or config.yaml
2. Click "Sync now" button in dashboard
3. Check target calendar for events

## Docker Deployment

```bash
# Build image
docker build -t skylight-calendar-proxy:latest .

# Run container
docker run -d \
  --name skylight-proxy \
  -p 8000:8000 \
  -v $(pwd)/config.yaml:/app/config.yaml:ro \
  -v $(pwd)/service-account-key.json:/app/service-account-key.json:ro \
  -e GOOGLE_SERVICE_ACCOUNT_FILE=/app/service-account-key.json \
  -e TARGET_CALENDAR_ID=your-calendar-id@group.calendar.google.com \
  skylight-calendar-proxy:latest
```

Or use `docker-compose.yml`:

```yaml
version: '3.8'
services:
  skylight-proxy:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./config.yaml:/app/config.yaml:ro
      - ./service-account-key.json:/app/service-account-key.json:ro
    environment:
      - GOOGLE_SERVICE_ACCOUNT_FILE=/app/service-account-key.json
      - TARGET_CALENDAR_ID=${TARGET_CALENDAR_ID}
      - DEFAULT_TIMEZONE=${DEFAULT_TIMEZONE:-America/New_York}
    restart: unless-stopped
```

## Testing

```bash
# Run unit tests
pytest backend/tests/unit/

# Run integration tests (requires Google API access)
pytest backend/tests/integration/

# Run all tests
pytest backend/tests/
```

## Troubleshooting

### Service Account Permissions

- Ensure service account has access to source calendars
- Verify target calendar sharing permissions
- Check service account email matches shared calendars

### Sync Failures

- Check logs for specific error messages
- Verify network connectivity to ICS URLs
- Ensure time window includes events you expect
- Check Google API quota limits

### UI Not Loading

- Verify FastAPI server is running
- Check port 8000 is not in use
- Review browser console for errors
- Check firewall rules if accessing remotely

## Next Steps

- Add more calendar sources via UI
- Configure sync interval for automatic syncing
- Monitor sync status in dashboard
- Review logs for any issues

