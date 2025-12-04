# SkyLightClean

SkyLightClean is a SkyLight Proxy calendar to help with calendar sync issues. It aggregates events from multiple Google Calendars and ICS feeds into a single, clean calendar that your Skylight device can reliably sync with.

## For Administrators (One-Time Setup)

**Note**: The Google Cloud setup below is a **one-time task** performed by the administrator. Once complete, family members can manage their calendars through the simple web UI.

### Prerequisites

- Docker and Docker Compose
- Google Cloud Project with Calendar API enabled (one-time setup)
- Google Service Account with Calendar API access (one-time setup)

### Initial Setup (Admin Only)

1. **Google Cloud Setup** (one-time):
   ```bash
   # 1. Create Google Cloud Project (or use existing)
   # 2. Enable Google Calendar API
   # 3. Create Service Account:
   #    - Go to IAM & Admin → Service Accounts
   #    - Create service account (e.g., "skylight-proxy")
   #    - Download JSON key file
   # 4. Create target calendar (e.g., "SkylightClean")
   # 5. Share target calendar with service account:
   #    - Grant "Make changes to events" permission
   ```

2. **Deploy the Service:**
   ```bash
   # Clone repository
   git clone <repo-url>
   cd SkyLightClean
   
   # Configure environment
   cd backend
   cp .env.example .env
   # Edit .env with your Google service account file path and target calendar ID
   cp config.yaml.example config.yaml
   # Edit config.yaml with basic settings
   
   # Build and start
   cd ..
   ./scripts/build.sh    # Build Docker image
   ./scripts/start.sh     # Start container
   ```

3. **Share Service Account Email with Family:**
   - Find the service account email in your downloaded JSON key file (look for `"client_email"`)
   - Share this email with family members (e.g., `skylight-proxy@your-project.iam.gserviceaccount.com`)
   - They'll need this to share their calendars

### Docker Management (Admin)

Use the helper scripts in the `scripts/` directory:

- `./scripts/start.sh` - Start container
- `./scripts/stop.sh` - Stop container
- `./scripts/restart.sh` - Restart container
- `./scripts/logs.sh` - View logs (`-f` to follow)
- `./scripts/status.sh` - Check status
- `./scripts/build.sh` - Build image
- `./scripts/shell.sh` - Open shell in container

See `scripts/README.md` for detailed usage.

---

## For Family Members (Daily Usage)

Once the administrator has set up the service, family members can manage their calendars through the simple web interface - **no technical knowledge required**.

### Accessing the Web UI

Open your browser to: **http://localhost:8000** (or the IP address provided by the admin)

### Adding Your Google Calendar

1. **Share your calendar with the service account:**
   - Open Google Calendar
   - Find your calendar in the left sidebar
   - Click the three dots next to your calendar name
   - Select "Settings and sharing"
   - Under "Share with specific people", click "Add people"
   - Enter the service account email (provided by admin)
   - Select "See all event details"
   - Click "Send"

2. **Add calendar to the proxy:**
   - Go to http://localhost:8000/sources
   - Click "Add Source"
   - Select "Google Calendar" as the type
   - Enter your calendar ID (usually "primary" for your main calendar, or ask admin for help)
   - Enter a display name (e.g., "Mom's Calendar")
   - Click "Save"

### Adding an ICS Feed (TeamSnap, School, etc.)

1. **Get the ICS feed URL:**
   - Find the calendar subscription link (usually ends in `.ics`)
   - Copy the full URL

2. **Add to proxy:**
   - Go to http://localhost:8000/sources
   - Click "Add Source"
   - Select "ICS Feed" as the type
   - Paste the ICS URL
   - Enter a display name (e.g., "U10 Lacrosse")
   - Optionally add a prefix (e.g., "[LAX] ") to identify events
   - Click "Save"

### Managing Your Calendars

- **View all sources**: Go to "Sources" page
- **Edit a source**: Click "Edit" next to any source
- **Enable/Disable**: Toggle the enabled checkbox to temporarily include/exclude a calendar
- **Delete**: Click "Delete" to remove a calendar (you can always add it back)

### Monitoring Sync Status

- **Dashboard**: View overall sync status and recent activity
- **Sync Now**: Click "Sync Now" button to trigger an immediate sync
- **Source Status**: See which sources synced successfully and which had errors

---

## Documentation

- **Family User Guide**: `FAMILY_USER_GUIDE.md` - Simple guide for non-technical users
- **Backend README**: `backend/README.md` - Detailed technical documentation
- **Scripts README**: `scripts/README.md` - Docker management scripts
- **API Documentation**: http://localhost:8000/docs (when running)

## Features

- Aggregate events from multiple Google Calendars and ICS feeds
- Normalize and sanitize events for Skylight compatibility
- Simple web UI for managing sources (no technical knowledge needed)
- Automatic syncing with configurable intervals
- Partial failure handling - one source failure doesn't stop others

## License

MIT License
