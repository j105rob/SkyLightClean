# Tasks: Skylight Calendar Proxy

**Input**: Design documents from `/specs/001-calendar-proxy-ui/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL - not explicitly requested in spec. Focus on implementation tasks.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `backend/tests/` (per plan.md structure)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per implementation plan in backend/
- [x] T002 Initialize Python project with requirements.txt including FastAPI, google-api-python-client, icalendar, httpx, pydantic, python-dotenv, jinja2, pyyaml, watchdog, tenacity, pytest, pytest-asyncio, pytest-mock
- [x] T003 [P] Create backend/src/models/__init__.py
- [x] T004 [P] Create backend/src/services/__init__.py
- [x] T005 [P] Create backend/src/api/__init__.py
- [x] T006 [P] Create backend/tests/__init__.py
- [x] T007 [P] Create backend/tests/unit/__init__.py
- [x] T008 [P] Create backend/tests/integration/__init__.py
- [x] T009 [P] Create backend/tests/fixtures/__init__.py
- [x] T010 [P] Create backend/src/ui/static/ directory
- [x] T011 [P] Create backend/src/ui/templates/ directory
- [x] T012 Create Dockerfile in backend/ with Python 3.11 base image
- [x] T013 Create docker-compose.yml in backend/ for local development
- [x] T014 Create .env.example in backend/ with GOOGLE_SERVICE_ACCOUNT_FILE, TARGET_CALENDAR_ID, DEFAULT_TIMEZONE placeholders
- [x] T015 Create config.yaml.example in backend/ with sample configuration structure

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T016 [P] Create CalendarSource model in backend/src/models/calendar_source.py with id, type, calendar_id, url, display_name, enabled, prefix_summary, tags fields and validation
- [x] T017 [P] Create InternalEvent model in backend/src/models/internal_event.py with id, source_id, source_event_id, summary, description, start, end, all_day, timezone, location, tags fields
- [x] T018 [P] Create SyncStatus model in backend/src/models/sync_status.py with last_sync_time, last_sync_success, last_sync_error, sync_in_progress, events_read_total, events_written_total, source_statuses fields
- [x] T019 [P] Create AppConfig model in backend/src/models/config.py with timezone, target_calendar_id, window_days_past, window_days_future, sync_interval_seconds, sources fields using Pydantic
- [x] T020 [P] Create TargetCalendar model in backend/src/models/config.py (or separate file) with calendar_id, timezone, window_days_past, window_days_future fields
- [x] T021 Implement ConfigStore service in backend/src/services/config_store.py to load/save YAML config with Pydantic validation
- [x] T022 Implement file watching in backend/src/services/config_store.py using watchdog library for hot reload
- [x] T023 Setup environment configuration management in backend/src/api/dependencies.py to load from .env using python-dotenv
- [x] T024 Configure structured logging infrastructure in backend/src/api/main.py with appropriate log levels and formatting
- [x] T025 Setup error handling middleware in backend/src/api/main.py for consistent error responses
- [x] T026 Create base FastAPI app structure in backend/src/api/main.py with basic routing setup
- [x] T027 [P] Create backend/src/api/routes/__init__.py
- [x] T028 [P] Create backend/src/api/routes/health.py with GET /health endpoint returning {"status": "ok"}

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Sync Multiple Calendar Sources to Skylight (Priority: P1) 🎯 MVP

**Goal**: Aggregate events from multiple calendar sources (Google Calendars and ICS feeds), normalize them, and publish to target Google Calendar

**Independent Test**: Configure at least one Google Calendar source and one ICS source, run a sync, verify events from both sources appear correctly in target calendar with normalized formatting

### Implementation for User Story 1

- [x] T029 [US1] Implement Google Calendar provider interface in backend/src/services/google_calendar_provider.py with get_events(start, end) method using google-api-python-client and service account auth
- [x] T030 [US1] Implement ICS provider interface in backend/src/services/ics_provider.py with get_events(start, end) method using httpx to fetch and icalendar to parse
- [x] T031 [US1] Implement event ID generation in backend/src/services/event_normalizer.py using SHA-256 hash of "{source_id}:{source_event_id}:{start_iso}"
- [x] T032 [US1] Implement timezone normalization in backend/src/services/event_normalizer.py converting all events to configured default timezone using pytz/zoneinfo
- [x] T033 [US1] Implement event sanitization in backend/src/services/event_normalizer.py stripping attachments, conferencing details, attendee lists per FR-005
- [x] T034 [US1] Implement recurring event expansion in backend/src/services/event_normalizer.py using dateutil.rrule to expand within time window
- [x] T035 [US1] Implement event normalization pipeline in backend/src/services/event_normalizer.py that applies all transformations (timezone, sanitization, prefix, tags)
- [x] T036 [US1] Implement target calendar publisher in backend/src/services/target_publisher.py with publish(events) method using delete-and-recreate strategy per FR-008
- [x] T037 [US1] Implement rate limiting and retry logic in backend/src/services/target_publisher.py using tenacity library with exponential backoff for Google API 429 errors
- [x] T038 [US1] Implement sync engine orchestration in backend/src/services/sync_engine.py that loads enabled sources, fetches events, normalizes, aggregates, and publishes
- [x] T039 [US1] Implement partial failure handling in backend/src/services/sync_engine.py where one source failure doesn't prevent other sources from syncing per FR-021
- [x] T040 [US1] Implement sync status tracking in backend/src/services/sync_engine.py updating SyncStatus model throughout sync process
- [x] T041 [US1] Add comprehensive logging in backend/src/services/sync_engine.py for sync start/end times, event counts per source, errors with stack traces per FR-010
- [x] T042 [US1] Create CLI command or one-shot sync script in backend/src/cli/sync.py (or main.py) to trigger sync manually
- [x] T043 [US1] Integrate sync engine with config store in backend/src/services/sync_engine.py to load sources from configuration

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently - can sync calendars via CLI/config without UI

---

## Phase 4: User Story 2 - Manage Calendar Sources via Web UI (Priority: P2)

**Goal**: Add, edit, enable, disable, and remove calendar sources through web UI without editing config files

**Independent Test**: Access web UI, add new calendar source, edit settings, disable it, verify disabled sources are skipped during sync

### Implementation for User Story 2

- [x] T044 [US2] Create base HTML template in backend/src/ui/templates/base.html with navigation and common layout
- [x] T045 [US2] Create sources list page template in backend/src/ui/templates/sources.html displaying all sources with type, display name, enabled status
- [x] T046 [US2] Create source form template in backend/src/ui/templates/source_form.html for add/edit with fields for type, display name, calendar_id/url, prefix, tags, enabled
- [x] T047 [US2] Configure Jinja2Templates in backend/src/api/main.py for server-side rendering
- [x] T048 [US2] Implement GET /sources route in backend/src/api/routes/sources.py rendering sources.html template
- [x] T049 [US2] Implement GET /sources/new route in backend/src/api/routes/sources.py rendering source_form.html for adding
- [x] T050 [US2] Implement GET /sources/{source_id}/edit route in backend/src/api/routes/sources.py rendering source_form.html for editing
- [x] T051 [US2] Implement GET /api/sources endpoint in backend/src/api/routes/sources.py returning JSON list of sources
- [x] T052 [US2] Implement POST /api/sources endpoint in backend/src/api/routes/sources.py creating new source with validation (duplicate ID check, URL format, required fields)
- [x] T053 [US2] Implement PUT /api/sources/{source_id} endpoint in backend/src/api/routes/sources.py updating existing source
- [x] T054 [US2] Implement DELETE /api/sources/{source_id} endpoint in backend/src/api/routes/sources.py removing source
- [x] T055 [US2] Implement form validation in backend/src/api/routes/sources.py showing inline errors for empty URL, duplicate ID, invalid URL format per FR-020
- [x] T056 [US2] Integrate source CRUD endpoints with config_store in backend/src/api/routes/sources.py to persist changes to config.yaml
- [x] T057 [US2] Add POST /sources route in backend/src/api/routes/sources.py handling form submission and redirecting to sources list
- [x] T058 [US2] Add POST /sources/{source_id}/edit route in backend/src/api/routes/sources.py handling form submission for updates
- [x] T059 [US2] Add POST /sources/{source_id}/delete route in backend/src/api/routes/sources.py handling deletion from UI
- [x] T060 [US2] Ensure config changes trigger hot reload in backend/src/api/routes/sources.py so sync engine picks up changes per FR-024

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - can manage sources via UI and sync works with UI-configured sources

---

## Phase 5: User Story 3 - Monitor Sync Status and Trigger Manual Sync (Priority: P2)

**Goal**: View sync status, trigger manual syncs, see last sync time and success/failure status

**Independent Test**: View dashboard, trigger manual sync, verify sync status updates with new sync time and result

### Implementation for User Story 3

- [x] T061 [US3] Create dashboard template in backend/src/ui/templates/dashboard.html displaying config summary, global sync status, sources list with status
- [x] T062 [US3] Implement GET / route in backend/src/api/routes/status.py rendering dashboard.html template
- [x] T063 [US3] Implement GET /api/status endpoint in backend/src/api/routes/status.py returning SyncStatus JSON with last_sync_time, last_sync_success, last_sync_error, sync_in_progress, event counts
- [x] T064 [US3] Implement GET /api/config endpoint in backend/src/api/routes/status.py returning configuration summary (target calendar, timezone, sync window) with secrets redacted
- [x] T065 [US3] Implement POST /api/sync endpoint in backend/src/api/routes/sync.py triggering manual sync asynchronously and returning 202 Accepted
- [x] T066 [US3] Implement sync lock mechanism in backend/src/api/routes/sync.py preventing concurrent syncs (return 409 if sync in progress)
- [x] T067 [US3] Add "Sync now" button to dashboard template in backend/src/ui/templates/dashboard.html that calls POST /api/sync
- [x] T068 [US3] Display sync status indicators in dashboard template showing last sync time, success/failure, error message if failed
- [x] T069 [US3] Display sync in progress indicator in dashboard template when sync_in_progress is true
- [x] T070 [US3] Display per-source status in sources list showing error indicators for failed sources per FR-014
- [x] T071 [US3] Integrate sync endpoint with sync_engine in backend/src/api/routes/sync.py to trigger sync operation
- [x] T072 [US3] Update sync status in real-time or via polling in dashboard template to show current sync state

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently - full sync functionality with UI management and status monitoring

---

## Phase 6: User Story 4 - Configure Per-Source Options (Priority: P3)

**Goal**: Customize event display with prefixes, tags, and display names per source

**Independent Test**: Configure source with prefix and tags, run sync, verify events in target calendar have prefix applied and tags included

### Implementation for User Story 4

- [x] T073 [US4] Implement prefix application in backend/src/services/event_normalizer.py prepending prefix_summary to event summaries when source has prefix configured
- [x] T074 [US4] Implement tag application in backend/src/services/event_normalizer.py adding source tags to InternalEvent.tags field
- [x] T075 [US4] Ensure prefix and tags fields are editable in source form template in backend/src/ui/templates/source_form.html
- [x] T076 [US4] Update source validation in backend/src/api/routes/sources.py to accept prefix_summary and tags fields
- [x] T077 [US4] Verify prefix appears in target calendar events after sync in integration test or manual verification
- [x] T078 [US4] Verify tags are stored in InternalEvent model and available for future filtering/processing

**Checkpoint**: All user stories should now be independently functional with full feature set

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T079 [P] Add automatic sync scheduler in backend/src/services/sync_scheduler.py running sync at configured interval (sync_interval_seconds) when > 0
- [x] T080 [P] Implement GET /api/google/calendars endpoint in backend/src/api/routes/sources.py listing available Google Calendars for UI selection
- [x] T081 [P] Add basic CSS styling in backend/src/ui/static/style.css for improved UI appearance
- [x] T082 [P] Add error pages (404, 500) in backend/src/ui/templates/ for better error handling
- [x] T083 [P] Add request validation middleware in backend/src/api/main.py for consistent error responses
- [x] T084 [P] Add health check integration with sync status in backend/src/api/routes/health.py
- [x] T085 [P] Create comprehensive README.md in backend/ with setup instructions, configuration guide, troubleshooting
- [x] T086 [P] Add Docker build optimization and multi-stage builds in backend/Dockerfile
- [x] T087 [P] Add environment variable validation on startup in backend/src/api/main.py
- [x] T088 [P] Add graceful shutdown handling in backend/src/api/main.py for in-progress syncs
- [x] T089 [P] Run quickstart.md validation ensuring all setup steps work correctly
- [x] T090 [P] Add logging configuration file or environment-based log levels
- [x] T091 [P] Add request ID tracking for better debugging in backend/src/api/main.py
- [x] T092 [P] Add CORS configuration if needed for future frontend separation in backend/src/api/main.py

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Uses config_store from Foundational, integrates with US1 sync engine
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - Uses sync_engine from US1, config_store from Foundational
- **User Story 4 (P3)**: Can start after Foundational (Phase 2) - Enhances event_normalizer from US1

### Within Each User Story

- Models before services (already done in Foundational phase)
- Services before endpoints/UI
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T003-T011)
- All Foundational model tasks marked [P] can run in parallel (T016-T020)
- Once Foundational phase completes, US1, US2, US3 can start in parallel (if team capacity allows)
- US4 can start after US1 normalizer is complete
- Polish phase tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Models can be created in parallel (already done in Foundational):
# T016: CalendarSource model
# T017: InternalEvent model  
# T018: SyncStatus model

# Providers can be implemented in parallel:
Task: "Implement Google Calendar provider in backend/src/services/google_calendar_provider.py"
Task: "Implement ICS provider in backend/src/services/ics_provider.py"

# Normalizer components can be implemented in parallel:
Task: "Implement event ID generation in backend/src/services/event_normalizer.py"
Task: "Implement timezone normalization in backend/src/services/event_normalizer.py"
Task: "Implement event sanitization in backend/src/services/event_normalizer.py"
Task: "Implement recurring event expansion in backend/src/services/event_normalizer.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently - configure sources in config.yaml, run sync via CLI, verify events in target calendar
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP - core sync works!)
3. Add User Story 2 → Test independently → Deploy/Demo (Can manage sources via UI)
4. Add User Story 3 → Test independently → Deploy/Demo (Full visibility and control)
5. Add User Story 4 → Test independently → Deploy/Demo (Enhanced customization)
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (core sync)
   - Developer B: User Story 2 (UI for sources) - can start after Foundational
   - Developer C: User Story 3 (status/sync trigger) - can start after Foundational + US1 sync engine
3. Stories complete and integrate independently
4. Developer A: User Story 4 (enhancements) - after US1 normalizer

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Focus on implementation - tests are optional and not included in task list
- Config changes via UI should trigger hot reload without service restart per FR-024

