# Skylight Calendar Proxy

A self-hosted calendar proxy service that aggregates events from multiple Google Calendars and ICS feeds, normalizes them, and publishes to a single target Google Calendar for Skylight device sync.

## Features

- **Multi-source aggregation**: Combine Google Calendars and ICS feeds into one calendar
- **Event normalization**: Timezone normalization, sanitization, and prefix/tag support
- **Web UI**: Simple interface for managing sources and monitoring sync status
- **Automatic syncing**: Configurable sync intervals
- **Partial failure handling**: One source failure doesn't prevent others from syncing

## Architecture Overview

### Admin vs. Family User Roles

**Admin (Technical User)** - One-time setup:
- Google Cloud Project setup
- Service account creation
- Docker deployment
- Initial configuration

**Family Members (Non-Technical)** - Ongoing usage:
- Share calendars with service account (via Google Calendar UI)
- Add/edit calendars via web UI
- Monitor sync status via dashboard

## Prerequisites

- Python 3.11+ (for local development)
- Docker and Docker Compose (for deployment)
- Google Cloud Project with Calendar API enabled
- Google Service Account with Calendar API access
- Target Google Calendar created

## Admin Setup Guide

### 1. Google Cloud Setup (One-Time)

**Note**: This is a one-time setup task. Once complete, family members can use the web UI without any Google Cloud knowledge.

1. **Create Google Cloud Project** (or use existing)
   - Go to https://console.cloud.google.com
   - Create new project or select existing

2. **Enable Google Calendar API**
   - Navigate to APIs & Services → Library
   - Search for "Google Calendar API"
   - Click "Enable"

3. **Create Service Account**
   - Go to IAM & Admin → Service Accounts
   - Click "Create Service Account"
   - Name: `skylight-proxy` (or your choice)
   - Click "Create and Continue"
   - Skip role assignment (not needed)
   - Click "Done"

4. **Download Service Account Key**
   - Click on the created service account
   - Go to "Keys" tab
   - Click "Add Key" → "Create new key"
   - Select JSON format
   - Download and save securely
   - **Note the service account email** (e.g., `skylight-proxy@your-project.iam.gserviceaccount.com`) - share this with family members

5. **Create Target Calendar**
   - Open Google Calendar
   - Create new calendar named "SkylightClean" (or your choice)
   - Settings → Share with specific people
   - Add service account email
   - Grant "Make changes to events" permission

### 2. Installation & Deployment

**Option A: Docker (Recommended)**

```bash
# Clone repository
git clone <repo-url>
cd SkyLightClean

# Configure environment
cd backend
cp .env.example .env
# Edit .env with your settings:
# GOOGLE_SERVICE_ACCOUNT_FILE=/path/to/service-account-key.json
# TARGET_CALENDAR_ID=your-target-calendar-id@group.calendar.google.com
# DEFAULT_TIMEZONE=America/New_York

cp config.yaml.example config.yaml
# Edit config.yaml with your target calendar settings

# Build and start
cd ..
./scripts/build.sh    # Build Docker image
./scripts/start.sh    # Start container
```

**Option B: Local Development**

```bash
# Clone repository
cd SkyLightClean/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure (same as Docker)
cp .env.example .env
cp config.yaml.example config.yaml
# Edit both files

# Run
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Share Service Account Email with Family

After setup, provide family members with:
- **Service Account Email**: `skylight-proxy@your-project.iam.gserviceaccount.com` (from step 1.4)
- **Web UI URL**: `http://localhost:8000` (or your server IP)
- **Instructions**: See "For Family Members" section below

## For Family Members (Non-Technical Users)

### Sharing Your Google Calendar

1. Open Google Calendar (calendar.google.com)
2. Find your calendar in the left sidebar
3. Click the three dots (⋮) next to your calendar name
4. Select "Settings and sharing"
5. Scroll to "Share with specific people"
6. Click "Add people"
7. Enter the service account email (provided by admin)
8. Select permission: **"See all event details"**
9. Click "Send"

**Repeat for each calendar you want to include** (work, personal, etc.)

### Adding Calendars via Web UI

1. **Access the web UI**: Open http://localhost:8000 (or URL provided by admin)

2. **Add Google Calendar Source:**
   - Click "Sources" in the navigation
   - Click "Add Source"
   - Select "Google Calendar"
   - Enter:
     - **Source ID**: A unique name (e.g., "mom_work")
     - **Calendar ID**: Usually "primary" for your main calendar, or ask admin
     - **Display Name**: How you want it to appear (e.g., "Mom's Work Calendar")
   - Optionally add a prefix (e.g., "[Work] ") to identify events
   - Click "Save"

3. **Add ICS Feed (TeamSnap, School, etc.):**
   - Click "Add Source"
   - Select "ICS Feed"
   - Enter:
     - **Source ID**: A unique name (e.g., "teamsnap_u10")
     - **URL**: The ICS feed URL (ends in .ics)
     - **Display Name**: How you want it to appear (e.g., "U10 Lacrosse")
   - Optionally add a prefix (e.g., "[LAX] ")
   - Click "Save"

### Managing Your Calendars

- **View all sources**: Go to "Sources" page
- **Edit**: Click "Edit" to change settings
- **Enable/Disable**: Toggle to temporarily include/exclude a calendar
- **Delete**: Remove a calendar (can always add it back)

### Monitoring Sync

- **Dashboard**: View overall sync status
- **Sync Now**: Click button to sync immediately
- **Status**: See which calendars synced successfully

## Configuration

### Environment Variables (.env)

- `GOOGLE_SERVICE_ACCOUNT_FILE`: Path to service account JSON key file
- `TARGET_CALENDAR_ID`: Target Google Calendar ID
- `DEFAULT_TIMEZONE`: Default timezone for event normalization (default: America/New_York)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR) - default: INFO

### Config File (config.yaml)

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
```

**Note**: Sources can be added via web UI - no need to edit config.yaml manually.

### Source Configuration Options

Each source supports:
- `id`: Unique identifier (alphanumeric, underscores, hyphens)
- `type`: `google_calendar` or `ics`
- `calendar_id`: Google Calendar ID (for google_calendar type)
- `url`: ICS feed URL (for ics type)
- `display_name`: Human-readable name
- `enabled`: Enable/disable source
- `prefix_summary`: Prefix to prepend to event summaries (e.g., "[LAX] ")
- `tags`: List of tags for events (for future filtering)

## Docker Deployment

The project includes helper scripts in the `scripts/` directory:

- `./scripts/build.sh` - Build Docker image
- `./scripts/start.sh` - Start container (with validation)
- `./scripts/stop.sh` - Stop container
- `./scripts/restart.sh` - Restart container
- `./scripts/logs.sh` - View logs (`-f` to follow)
- `./scripts/status.sh` - Check container and health status
- `./scripts/shell.sh` - Open shell in container

See `scripts/README.md` for detailed usage.

## Manual Sync (CLI)

Run sync manually via CLI:

```bash
cd backend
python src/cli/sync.py
```

## Troubleshooting

### Service Account Permissions

- Ensure service account has access to source calendars
- Verify target calendar sharing permissions
- Check service account email matches shared calendars
- **For family members**: Make sure they shared their calendars with the correct service account email

### Sync Failures

- Check logs: `./scripts/logs.sh` (Docker) or check console output (local)
- Verify network connectivity to ICS URLs
- Ensure time window includes events you expect
- Check Google API quota limits
- Verify calendar sharing permissions

### UI Not Loading

- Verify FastAPI server is running: `./scripts/status.sh`
- Check port 8000 is not in use
- Review browser console for errors
- Check container logs: `./scripts/logs.sh`

### Docker Issues

- Check container status: `docker-compose ps`
- View logs: `./scripts/logs.sh`
- Verify .env file is configured correctly
- Ensure service account key file path is correct

### Common Family User Issues

**"Calendar not syncing"**
- Verify calendar is shared with service account email
- Check that source is enabled in web UI
- Check sync status on dashboard for error messages

**"Can't find my calendar ID"**
- For most users: Use "primary" for main calendar
- Ask admin to help find calendar ID
- Admin can use `/api/sources/google/calendars` endpoint to list available calendars

## API Documentation

API documentation available at `/docs` when server is running.

## License

MIT License
