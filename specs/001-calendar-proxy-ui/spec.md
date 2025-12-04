# Feature Specification: Skylight Calendar Proxy

**Feature Branch**: `001-calendar-proxy-ui`  
**Created**: 2025-12-04  
**Status**: Draft  
**Input**: User description: "Here's an updated spec with the \"simple UI to add calendars for processing\" baked in. I'll keep everything else intact and just extend where needed."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sync Multiple Calendar Sources to Skylight (Priority: P1)

A user wants to aggregate events from multiple calendar sources (Google Calendars and ICS feeds) into a single, clean calendar that their Skylight device can reliably display. The system automatically fetches events from all enabled sources, normalizes them, and publishes them to a target Google Calendar that Skylight syncs with.

**Why this priority**: This is the core value proposition - solving the unreliable Skylight sync problem by providing a deterministic, controlled calendar feed. Without this, the entire feature has no purpose.

**Independent Test**: Can be fully tested by configuring at least one Google Calendar source and one ICS source, running a sync, and verifying that events from both sources appear correctly in the target calendar. The test delivers a working calendar aggregation system even without the UI.

**Acceptance Scenarios**:

1. **Given** the system has one Google Calendar source and one ICS source configured, **When** a sync runs, **Then** events from both sources appear in the target calendar with normalized formatting
2. **Given** a source calendar has events with attachments and conference links, **When** a sync runs, **Then** those fields are stripped from events in the target calendar
3. **Given** events from different sources have different time zones, **When** a sync runs, **Then** all events are normalized to the configured default time zone while preserving correct time semantics
4. **Given** a source calendar has recurring events, **When** a sync runs, **Then** recurring events are expanded into explicit instances within the configured time window (e.g., next 90 days)
5. **Given** a sync fails for one source due to network error, **When** the sync completes, **Then** events from other sources are still published successfully

---

### User Story 2 - Manage Calendar Sources via Web UI (Priority: P2)

A user wants to add, edit, enable, disable, and remove calendar sources through a simple web interface without needing to edit configuration files or SSH into the server. The UI displays current sources, their status, and allows configuration of basic options like display names and prefixes.

**Why this priority**: This addresses the convenience problem - making the system accessible to non-technical users and reducing friction for technical users. However, the core sync functionality (P1) can work without the UI using configuration files.

**Independent Test**: Can be fully tested by accessing the web UI, adding a new calendar source, editing its settings, disabling it, and verifying that disabled sources are skipped during sync. The test delivers a complete source management experience.

**Acceptance Scenarios**:

1. **Given** the user accesses the web UI, **When** they view the sources page, **Then** they see a list of all configured sources with their type, display name, enabled status, and last sync status
2. **Given** the user wants to add a new Google Calendar source, **When** they fill out the add source form with calendar ID and display name, **Then** the source is saved and appears in the sources list
3. **Given** the user wants to add a new ICS source, **When** they fill out the form with URL and display name, **Then** the source is saved and appears in the sources list
4. **Given** a source is enabled, **When** the user disables it via the UI, **Then** that source is skipped during the next sync
5. **Given** the user attempts to add a source with a duplicate ID, **When** they submit the form, **Then** an error message is displayed and the source is not saved
6. **Given** the user attempts to add a source with an invalid URL, **When** they submit the form, **Then** a validation error is shown

---

### User Story 3 - Monitor Sync Status and Trigger Manual Sync (Priority: P2)

A user wants to see when the last sync occurred, whether it succeeded or failed, and be able to trigger a manual sync on demand. The UI displays sync status, basic metrics, and provides a "Sync now" button.

**Why this priority**: Users need visibility into system health and control over when syncs happen. This builds trust and allows troubleshooting. However, the system can run automatically without this visibility.

**Independent Test**: Can be fully tested by viewing the dashboard, triggering a manual sync, and verifying that the sync status updates to show the new sync time and success/failure status. The test delivers complete operational visibility.

**Acceptance Scenarios**:

1. **Given** the user accesses the dashboard, **When** they view the sync status section, **Then** they see the last sync time, success/failure status, and a high-level error message if the last sync failed
2. **Given** the user wants to sync immediately, **When** they click "Sync now", **Then** a sync is triggered and the status updates to show the new sync time and result
3. **Given** a sync is in progress, **When** the user views the dashboard, **Then** they see an indication that a sync is currently running
4. **Given** a sync fails for a specific source, **When** the user views the sources list, **Then** they see an error indicator for that source with a brief error message

---

### User Story 4 - Configure Per-Source Options (Priority: P3)

A user wants to customize how events from each source are displayed in the target calendar by adding prefixes to event summaries, applying tags, and configuring display names. This allows better organization and identification of events from different sources.

**Why this priority**: This enhances usability and organization but is not essential for basic functionality. The system works without per-source customization, though events may be less organized.

**Independent Test**: Can be fully tested by configuring a source with a prefix and tags, running a sync, and verifying that events in the target calendar have the prefix applied and tags included. The test delivers enhanced event organization.

**Acceptance Scenarios**:

1. **Given** a source is configured with a summary prefix "[LAX] ", **When** a sync runs, **Then** all events from that source have "[LAX] " prepended to their summary in the target calendar
2. **Given** a source is configured with tags ["sports", "kid1"], **When** a sync runs, **Then** those tags are associated with events from that source (for future filtering/processing)
3. **Given** the user edits a source's display name, **When** they save the changes, **Then** the new display name appears in the sources list and is used in logs

---

### Edge Cases

- What happens when an ICS feed is temporarily unavailable (HTTP error, timeout)?
  - The system logs the error, skips that source for the current sync, continues with other sources, and displays an error status in the UI for that source

- How does the system handle Google API rate limiting?
  - The system implements backoff and retry within reasonable limits. If rate limiting persists, the sync fails gracefully, leaving the target calendar unchanged, and shows a failure status in the UI

- What happens when two sources have events with the same time and similar titles?
  - The system generates stable, deterministic event IDs based on source ID and source event ID to prevent duplication. Both events appear in the target calendar

- How does the system handle time zone changes (DST transitions)?
  - All events are normalized to the configured default time zone. All-day events are handled specially to avoid DST boundary issues

- What happens when a user adds an invalid calendar ID or URL?
  - The UI validates inputs (URL format, non-empty fields). If validation fails, the form shows errors and does not save the source

- How does the system handle very large calendars (thousands of events)?
  - The system processes events within the configured time window (e.g., 7 days past, 90 days future). Events outside this window are ignored

- What happens if the target calendar becomes full or reaches Google's event limit?
  - The system logs an error and fails the sync. The UI displays the error. Future versions may implement smarter event management

- How does the system handle events that span multiple days or have complex recurrence rules?
  - Recurring events are expanded into explicit instances within the time window. Multi-day events are preserved as-is with normalized time zones

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support one or more Google Calendar sources for event ingestion
- **FR-002**: System MUST support one or more ICS (iCal) HTTP sources for event ingestion
- **FR-003**: System MUST convert all ingested events into a common internal event representation
- **FR-004**: System MUST normalize event times to a configured default time zone while preserving original time semantics
- **FR-005**: System MUST strip attachments, conferencing details, and attendee lists from events when writing to target calendar
- **FR-006**: System MUST generate stable, deterministic event IDs to prevent duplication across sync runs
- **FR-007**: System MUST write final event list to a single target Google Calendar configured in the service
- **FR-008**: System MUST support full "reset sync" mode that deletes all existing events in target calendar within configured time window and recreates them
- **FR-009**: System MUST run as either a long-lived service with configurable sync interval or as a one-shot "sync now" job
- **FR-010**: System MUST log sync start/end times, event counts per source, and errors with stack traces
- **FR-011**: System MUST expose a simple health endpoint when running in service mode
- **FR-012**: System MUST provide a web UI accessible via browser on local network
- **FR-013**: UI MUST display summary of current configuration (target calendar, default timezone, sync window)
- **FR-014**: UI MUST display list of configured sources with ID, type, display name, enabled status, and last-sync status
- **FR-015**: UI MUST display global sync status including last full sync time, success/failure status, and high-level error message if failed
- **FR-016**: UI MUST allow adding new sources with fields for source type, display name, calendar ID or URL, optional prefix, optional tags, and enabled flag
- **FR-017**: UI MUST allow editing existing sources
- **FR-018**: UI MUST allow deleting existing sources
- **FR-019**: UI MUST provide a control to trigger manual full sync ("Sync now")
- **FR-020**: UI MUST validate inputs and show inline validation errors for obvious issues (empty URL, duplicate ID)
- **FR-021**: System MUST handle partial failures gracefully - if one source fails, other sources must still be processed and published
- **FR-022**: System MUST support per-source configuration including display name, summary prefix, tags, and enabled/disabled flag
- **FR-023**: System MUST handle recurring events by expanding them into explicit instances within configured time window (e.g., next 90 days)
- **FR-024**: System MUST persist source configuration changes made via UI without requiring service restart (or with minimal reload delay)

### Key Entities *(include if feature involves data)*

- **Calendar Source**: Represents a configured source of calendar events. Has attributes: unique ID, type (Google Calendar or ICS), location/calendar_id/URL, display name, enabled flag, optional summary prefix, optional tags, optional filters. Relationships: produces events that feed into the aggregation pipeline

- **Internal Event**: Represents a normalized calendar event in the system's internal format. Has attributes: internal ID (derived from source ID and source event ID), source ID reference, summary, description, start datetime, end datetime, all-day flag, normalized timezone, optional location, optional tags, raw source event data (for debugging). Relationships: originates from a Calendar Source, gets published to Target Calendar

- **Target Calendar**: Represents the destination Google Calendar where aggregated events are published. Has attributes: Google Calendar ID, configured time window (past/future days), default timezone. Relationships: receives events from the aggregation pipeline

- **Sync Status**: Represents the state of a sync operation. Has attributes: last sync timestamp, success/failure status, error message (if failed), event counts (read per source, written total), per-source sync status. Relationships: tracks the outcome of sync operations

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can add a new calendar source via the web UI in under 2 minutes without technical knowledge
- **SC-002**: System successfully aggregates events from at least 5 different sources (mix of Google Calendars and ICS feeds) into target calendar
- **SC-003**: Sync operations complete successfully 95% of the time when all sources are available and properly configured
- **SC-004**: When a sync runs, events appear in target calendar within 30 seconds of sync completion
- **SC-005**: System handles partial source failures gracefully - when one source fails, other sources still sync successfully 100% of the time
- **SC-006**: Users can view sync status and identify failed sources within 10 seconds of accessing the dashboard
- **SC-007**: Manual sync trigger completes and updates status within 60 seconds for typical calendar sizes (up to 500 events per source)
- **SC-008**: System maintains event accuracy - 100% of events from enabled sources appear in target calendar (within configured time window) with correct dates, times, and summaries
- **SC-009**: Users can configure and manage all calendar sources without editing configuration files or using command-line tools
- **SC-010**: System operates reliably with automatic syncs running every 10-60 minutes without manual intervention for 30 consecutive days
