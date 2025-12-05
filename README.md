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
   # 4. Create target calendar (e.g., "SkylightClean"):
   #    - Sign in to Google Calendar (calendar.google.com) with your regular Google account
   #      (NOT the service account - use your personal/admin Google account)
   #    - Click "+" next to "Other calendars" → "Create new calendar"
   #    - Name it (e.g., "SkylightClean") and create it
   #    - Go to calendar Settings → "Integrate calendar" to get the Calendar ID
   #    - Copy the Calendar ID (you'll need this for your .env file)
   # 5. Share target calendar with service account:
   #    - In the calendar's "Settings and sharing" page
   #    - Under "Share with specific people", click "Add people"
   #    - Enter the service account email (from your JSON key file's "client_email" field)
   #    - Grant "Make changes to events" permission
   #    - Click "Send"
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

## For Family Members

**👉 See [FAMILY_USER_GUIDE.md](FAMILY_USER_GUIDE.md) for complete instructions on managing your calendars.**

Once the administrator has set up the service, family members can manage their calendars through the simple web interface - **no technical knowledge required**.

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
