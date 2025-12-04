# Data Model: Skylight Calendar Proxy

**Date**: 2025-12-04  
**Feature**: 001-calendar-proxy-ui

## Entities

### CalendarSource

Represents a configured source of calendar events (Google Calendar or ICS feed).

**Attributes**:
- `id` (string, required, unique): Unique identifier for the source (e.g., "google_primary", "ics_teamsnap_u10")
- `type` (enum, required): Source type - `"google_calendar"` or `"ics"`
- `calendar_id` (string, conditional): For Google Calendar sources - calendar ID (e.g., "primary" or full calendar ID)
- `url` (string, conditional): For ICS sources - HTTP/HTTPS URL to ICS feed
- `display_name` (string, required): Human-readable name for UI display
- `enabled` (boolean, required): Whether this source is active (default: true)
- `prefix_summary` (string, optional): Prefix to prepend to event summaries (e.g., "[LAX] ")
- `tags` (array of strings, optional): Tags to associate with events from this source (e.g., ["sports", "kid1"])
- `filters` (object, optional): Future: include/exclude filters by keyword, date range, etc.

**Validation Rules**:
- `id` must be non-empty, alphanumeric with underscores/hyphens only
- `type` must be exactly "google_calendar" or "ics"
- If `type` is "google_calendar", `calendar_id` is required, `url` must be absent
- If `type` is "ics", `url` is required, `calendar_id` must be absent
- `url` must be valid HTTP/HTTPS URL if provided
- `display_name` must be non-empty
- `id` must be unique across all sources

**State Transitions**:
- Created → Enabled: User enables source
- Enabled → Disabled: User disables source
- Any state → Deleted: User removes source

**Relationships**:
- Produces multiple `InternalEvent` instances
- Referenced by `SyncStatus` per-source status

---

### InternalEvent

Represents a normalized calendar event in the system's internal format.

**Attributes**:
- `id` (string, required, unique): Internal event ID (deterministic hash from source)
- `source_id` (string, required): Reference to `CalendarSource.id`
- `source_event_id` (string, required): Original event ID from source (for deduplication)
- `summary` (string, required): Event title/summary (may include prefix)
- `description` (string, optional): Event description (sanitized)
- `start` (datetime, required): Event start time (normalized to default timezone)
- `end` (datetime, required): Event end time (normalized to default timezone)
- `all_day` (boolean, required): Whether this is an all-day event
- `timezone` (string, required): Normalized timezone (e.g., "America/New_York")
- `location` (string, optional): Event location
- `tags` (array of strings, optional): Tags from source configuration
- `raw` (object, optional): Raw source event data (for debugging/logging only, not persisted)

**Validation Rules**:
- `id` must be deterministic hash: `sha256(f"{source_id}:{source_event_id}:{start_iso}")`
- `start` must be before or equal to `end`
- `all_day` events should use `date` objects, not `datetime` (handled in normalization)
- `timezone` must be valid IANA timezone identifier
- `summary` must be non-empty after normalization

**State Transitions**:
- Created: During sync from source
- Normalized: After processing through normalization pipeline
- Published: Written to target calendar
- Deleted: Removed from target calendar (during sync)

**Relationships**:
- Originates from one `CalendarSource`
- Published to `TargetCalendar`

---

### TargetCalendar

Represents the destination Google Calendar where aggregated events are published.

**Attributes**:
- `calendar_id` (string, required): Google Calendar ID (e.g., "xxx@group.calendar.google.com")
- `timezone` (string, required): Default timezone for normalization (e.g., "America/New_York")
- `window_days_past` (integer, required): Days in past to include events (default: 7)
- `window_days_future` (integer, required): Days in future to include events (default: 90)

**Validation Rules**:
- `calendar_id` must be non-empty
- `timezone` must be valid IANA timezone identifier
- `window_days_past` must be >= 0
- `window_days_future` must be > 0

**Relationships**:
- Receives multiple `InternalEvent` instances

---

### SyncStatus

Represents the state and outcome of a sync operation.

**Attributes**:
- `last_sync_time` (datetime, optional): Timestamp of last completed sync
- `last_sync_success` (boolean, optional): Whether last sync succeeded
- `last_sync_error` (string, optional): High-level error message if failed
- `sync_in_progress` (boolean, required): Whether a sync is currently running
- `events_read_total` (integer, optional): Total events read from all sources
- `events_written_total` (integer, optional): Total events written to target
- `source_statuses` (object, optional): Per-source status map
  - Key: `source_id`
  - Value: `{success: boolean, events_read: integer, error: string}`

**Validation Rules**:
- `sync_in_progress` must be boolean
- If `last_sync_success` is false, `last_sync_error` should be present
- `source_statuses` keys must match existing `CalendarSource.id` values

**State Transitions**:
- Idle → In Progress: Sync starts
- In Progress → Success: Sync completes successfully
- In Progress → Failed: Sync fails (partial or complete)
- Any state → Idle: Sync completes (success or failure)

**Relationships**:
- References multiple `CalendarSource` instances via `source_statuses`

---

## Configuration Model

### AppConfig

Top-level application configuration.

**Attributes**:
- `timezone` (string, required): Default timezone
- `target_calendar_id` (string, required): Target calendar ID
- `window_days_past` (integer, required): Past window
- `window_days_future` (integer, required): Future window
- `sync_interval_seconds` (integer, required): Auto-sync interval (0 = disabled)
- `sources` (array of CalendarSource, required): List of configured sources

**Persistence**:
- Stored in YAML file (`config.yaml`)
- Loaded at startup
- Watched for changes (hot reload)
- Validated using Pydantic models

---

## Data Flow

1. **Source Ingestion**:
   - `CalendarSource` → Provider → Raw events → `InternalEvent` instances

2. **Normalization**:
   - `InternalEvent` → Normalizer → Normalized `InternalEvent` (timezone, sanitization, prefix)

3. **Aggregation**:
   - Multiple `InternalEvent` instances → Aggregator → Single list

4. **Publishing**:
   - List of `InternalEvent` → Publisher → Google Calendar API → `TargetCalendar`

5. **Status Tracking**:
   - Sync operation → `SyncStatus` (updated throughout process)

---

## Constraints & Business Rules

1. **Event ID Uniqueness**: `InternalEvent.id` must be unique within a sync run
2. **Source ID Uniqueness**: `CalendarSource.id` must be unique across all sources
3. **Time Window**: Only events within `[now - window_days_past, now + window_days_future]` are processed
4. **Enabled Sources Only**: Only `CalendarSource` with `enabled=true` are processed during sync
5. **Deterministic IDs**: Same source event always produces same `InternalEvent.id` across syncs
6. **Partial Failure**: One source failure does not prevent other sources from syncing

