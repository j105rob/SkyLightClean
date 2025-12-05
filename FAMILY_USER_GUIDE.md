# Skylight Calendar Proxy - Family User Guide

**For Non-Technical Users** - Simple steps to add your calendars to the family Skylight calendar.

Once the administrator has set up the service, family members can manage their calendars through the simple web interface - **no technical knowledge required**.

## What You Need

- The **service account email** (provided by admin, looks like: `skylight-proxy@something.iam.gserviceaccount.com`)
- The **web UI address** (usually: `http://localhost:8000` or an IP address)

## Accessing the Web UI

Open your browser to: **http://localhost:8000** (or the IP address provided by the admin)

## Step 1: Share Your Google Calendar

1. Open **Google Calendar** (calendar.google.com)
2. In the left sidebar, find the calendar you want to add
3. Click the **three dots (⋮)** next to the calendar name
4. Select **"Settings and sharing"**
5. Scroll down to **"Share with specific people"**
6. Click **"Add people"**
7. Paste the **service account email** (provided by admin)
8. Select permission: **"See all event details"**
9. Click **"Send"**

**Repeat this for each calendar** you want to include (work, personal, kids' calendars, etc.)

## Step 2: Add Calendar to the Proxy

1. Open your web browser
2. Go to the web UI address (provided by admin)
3. Click **"Sources"** in the top navigation
4. Click **"Add Source"** button

### For Google Calendars:

- Select **"Google Calendar"**
- **Source ID**: Enter a short name (e.g., "mom_work", "dad_personal")
- **Calendar ID**: Enter **"primary"** for your main calendar (or ask admin for help)
- **Display Name**: Enter how you want it to appear (e.g., "Mom's Work Calendar")
- **Prefix** (optional): Add something like "[Work] " to identify events
- Click **"Save"**

### For ICS Feeds (TeamSnap, School, etc.):

- Select **"ICS Feed"**
- **Source ID**: Enter a short name (e.g., "teamsnap_u10")
- **URL**: Paste the ICS feed URL (usually ends in `.ics`)
- **Display Name**: Enter how you want it to appear (e.g., "U10 Lacrosse")
- **Prefix** (optional): Add something like "[LAX] " to identify events
- Click **"Save"**

## Managing Your Calendars

- **View all calendars**: Go to "Sources" page
- **Edit**: Click "Edit" next to any calendar to change settings
- **Enable/Disable**: Check/uncheck the "Enabled" box to temporarily include/exclude a calendar
- **Delete**: Click "Delete" to remove a calendar (you can always add it back later)

## Checking Sync Status

- **Dashboard**: View overall sync status and see when last sync happened
- **Sync Now**: Click the "Sync Now" button to sync immediately
- **Status**: See which calendars synced successfully (green checkmark) or had errors (red X)

## Troubleshooting

**My calendar isn't showing up:**
- Make sure you shared it with the service account email (Step 1)
- Check that the source is "Enabled" in the Sources list
- Look at the Dashboard for error messages

**I don't know my calendar ID:**
- For most people, use **"primary"** for your main Google Calendar
- Ask the admin for help finding your calendar ID

**Need help?**
- Contact the admin (the person who set this up)
- Check the Dashboard for error messages

## Quick Reference

- **Web UI**: http://localhost:8000 (or address provided by admin)
- **Service Account Email**: (provided by admin)
- **Main Calendar ID**: Usually "primary"

