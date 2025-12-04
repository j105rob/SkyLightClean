# Research: Skylight Calendar Proxy

**Date**: 2025-12-04  
**Feature**: 001-calendar-proxy-ui

## Research Topics

### 1. Google Calendar API Authentication & Scopes

**Decision**: Use Service Account authentication for server-to-server access

**Rationale**: 
- Service accounts are ideal for automated services that don't require user interaction
- No OAuth flow needed - credentials can be stored securely in environment variables
- Service account can be granted access to specific calendars via sharing
- Simpler than user OAuth for a self-hosted service

**Scopes Required**:
- `https://www.googleapis.com/auth/calendar.readonly` - Read source calendars
- `https://www.googleapis.com/auth/calendar` - Read/write target calendar

**Alternatives Considered**:
- User OAuth: More complex, requires browser flow, tokens expire
- Domain-wide delegation: Overkill for single-user use case

**Implementation Notes**:
- Store service account JSON key file in mounted volume or environment variable
- Use `google.oauth2.service_account.Credentials` from `google-auth` library
- Share calendars with service account email address

---

### 2. ICS Parsing Library

**Decision**: Use `icalendar` library (Python)

**Rationale**:
- Mature, well-maintained library (actively maintained on PyPI)
- Handles RFC 5545 iCalendar format comprehensively
- Supports recurring events, timezones, and complex event properties
- Good documentation and community support
- Works well with Python's datetime handling

**Alternatives Considered**:
- `ics` library: Simpler API but less comprehensive
- Manual parsing: Too error-prone for production use

**Implementation Notes**:
- Use `icalendar.Calendar.from_ical()` to parse ICS content
- Handle `VEVENT` components and extract `RRULE` for recurrence
- Use `dateutil.rrule` for expanding recurring events
- Parse timezone information from `VTIMEZONE` components

---

### 3. Recurring Event Expansion

**Decision**: Expand recurring events into explicit instances using `dateutil.rrule`

**Rationale**:
- Skylight may have issues with complex RRULE patterns
- Explicit instances are easier to normalize and filter
- Allows per-instance customization (prefixes, tags)
- Simpler target calendar structure

**Implementation Notes**:
- Parse `RRULE` from ICS events
- Use `dateutil.rrule.rrulestr()` or `dateutil.rrule.rrule()` to generate instances
- Expand within configured time window (e.g., 7 days past, 90 days future)
- Handle `EXDATE` (excluded dates) and `RDATE` (included dates)
- For Google Calendar API, use `recurringEventId` to identify instances, but expand them explicitly

**Alternatives Considered**:
- Pass through RRULE: Risk of Skylight parsing issues
- Simplify RRULE: Complex logic, may lose information

---

### 4. Deterministic Event ID Generation

**Decision**: Use SHA-256 hash of `{source_id}:{source_event_id}:{start_time}`

**Rationale**:
- Ensures same event from same source always gets same ID
- Prevents duplicates across sync runs
- Includes start time to handle recurring event instances
- SHA-256 provides sufficient uniqueness for calendar events
- Deterministic allows safe delete-and-recreate sync strategy

**Implementation Notes**:
- Format: `hashlib.sha256(f"{source_id}:{source_event_id}:{start_iso}".encode()).hexdigest()`
- For Google Calendar: Use `event['id']` as source_event_id
- For ICS: Use `event.uid` + `event.dtstart` as source_event_id
- Truncate to reasonable length (e.g., first 32 chars) for Google Calendar ID limits

**Alternatives Considered**:
- UUID: Not deterministic, would create new events each sync
- Sequential IDs: Requires state tracking, more complex

---

### 5. Timezone Normalization

**Decision**: Normalize all events to configured default timezone (e.g., `America/New_York`)

**Rationale**:
- Simplifies target calendar structure
- Avoids timezone-related parsing issues in Skylight
- Preserves correct time semantics (converts, doesn't change meaning)
- Handles DST transitions correctly using `pytz` or `zoneinfo`

**Implementation Notes**:
- Use `pytz` (Python 3.9+) or `zoneinfo` (Python 3.9+) for timezone handling
- Convert `datetime` objects to default timezone: `dt.astimezone(default_tz)`
- For all-day events: Keep as `date` objects, don't convert (no timezone)
- Store normalized timezone in InternalEvent model
- Handle DST boundaries: Python's timezone libraries handle this automatically

**Alternatives Considered**:
- Keep original timezones: Risk of Skylight parsing issues
- UTC normalization: Less user-friendly, still needs conversion for display

---

### 6. FastAPI Server-Side Rendering

**Decision**: Use FastAPI with Jinja2 templates for simple server-side rendered UI

**Rationale**:
- FastAPI supports both REST API and HTML responses
- Jinja2 is standard, well-documented templating engine
- Server-side rendering keeps frontend dependencies minimal
- Single codebase, easier to maintain
- Sufficient for simple CRUD UI

**Implementation Notes**:
- Install `jinja2` and `python-multipart` (for forms)
- Use `FastAPI` with `Jinja2Templates` from `fastapi.templating`
- Create base template with navigation
- Forms submit to same FastAPI endpoints (POST)
- Use Pydantic models for form validation
- Return HTML for UI routes, JSON for API routes

**Alternatives Considered**:
- Separate React/Vue SPA: Overkill for simple UI, adds complexity
- Plain HTML + vanilla JS: More verbose, less maintainable

---

### 7. Configuration Storage

**Decision**: Use YAML file for configuration with file watching for hot reload

**Rationale**:
- YAML is human-readable and easy to edit manually if needed
- File-based storage is simple, no database required
- File watching allows config changes without restart (or minimal delay)
- YAML supports comments, helpful for documentation
- `pyyaml` is standard library

**Implementation Notes**:
- Store config in `config.yaml` in project root or configurable path
- Use `watchdog` library to watch for file changes
- Reload config on change (with lock to prevent race conditions)
- Validate config on load using Pydantic models
- Keep secrets (service account key) in environment variables, not YAML

**Structure**:
```yaml
timezone: "America/New_York"
target_calendar_id: "xxx@group.calendar.google.com"
window_days_past: 7
window_days_future: 90
sync_interval_seconds: 600
sources:
  - id: "google_primary"
    type: "google_calendar"
    calendar_id: "primary"
    display_name: "Primary"
    enabled: true
    prefix_summary: ""
    tags: []
```

**Alternatives Considered**:
- JSON: Less readable, no comments
- SQLite: Overkill for simple config, adds dependency
- Environment variables only: Hard to manage multiple sources

---

### 8. Error Handling & Partial Failures

**Decision**: Continue processing other sources when one source fails

**Rationale**:
- FR-021 requires graceful partial failure handling
- User should see events from available sources even if one fails
- Log errors per-source for debugging
- Update sync status to show which sources succeeded/failed

**Implementation Notes**:
- Wrap each source fetch in try/except
- Log error with source ID and error details
- Continue to next source on failure
- Track per-source status in SyncStatus
- UI displays per-source error indicators
- If target publish fails, don't update any events (atomic operation)

**Alternatives Considered**:
- Fail-fast: Violates requirement, poor user experience
- Retry all sources: May delay sync unnecessarily

---

### 9. Sync Strategy: Delete-and-Recreate vs Incremental

**Decision**: Use delete-and-recreate for v1 (FR-008), plan incremental for future

**Rationale**:
- Simpler to implement correctly
- Guarantees consistency (no stale events)
- FR-008 explicitly requires this approach
- Can optimize later if needed

**Implementation Notes**:
- Query target calendar for events in time window
- Delete all found events
- Insert all normalized events
- Use batch operations where possible for efficiency
- Consider rate limiting (Google API has quotas)

**Future Optimization**:
- Track event hashes/ETags to detect changes
- Only update changed events
- Handle deleted events (present in old sync, absent in new)

---

### 10. Rate Limiting & Backoff

**Decision**: Implement exponential backoff with jitter for Google API rate limits

**Rationale**:
- Google Calendar API has quotas (default: 1,000,000 queries/day, 100 queries/100 seconds/user)
- Need to handle 429 (Too Many Requests) responses gracefully
- Exponential backoff prevents overwhelming API
- Jitter prevents thundering herd

**Implementation Notes**:
- Use `tenacity` library or implement custom retry logic
- Retry on 429 with exponential backoff: 1s, 2s, 4s, 8s (max)
- Add random jitter (±20%)
- Max retries: 3-5 attempts
- Log retry attempts for observability

**Alternatives Considered**:
- Fixed delay: Less efficient, may still hit limits
- No retry: Poor user experience, frequent failures

---

## Summary

All technical decisions made with focus on:
- Simplicity and maintainability
- Reliability and error handling
- Minimal external dependencies
- Self-hosted, FOSS-friendly approach
- Extensibility for future features

No blocking unknowns remain. Ready to proceed to Phase 1 design.

