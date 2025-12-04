# Implementation Plan: Skylight Calendar Proxy

**Branch**: `001-calendar-proxy-ui` | **Date**: 2025-12-04 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-calendar-proxy-ui/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a self-hosted calendar proxy service that aggregates events from multiple Google Calendars and ICS feeds, normalizes them, and publishes to a single target Google Calendar for Skylight device sync. Includes a simple web UI for managing calendar sources, monitoring sync status, and triggering manual syncs. The service runs as a containerized Python application with a FastAPI backend and minimal frontend.

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: FastAPI, google-api-python-client, icalendar, httpx, pydantic, python-dotenv  
**Storage**: YAML/JSON configuration file (sources and settings), in-memory state for sync status  
**Testing**: pytest, pytest-asyncio, httpx (for async testing), pytest-mock  
**Target Platform**: Linux server (Docker container), accessible via local network  
**Project Type**: web (backend API + simple UI)  
**Performance Goals**: Sync completes within 60 seconds for typical calendar sizes (up to 500 events per source), UI responds within 1 second  
**Constraints**: Self-hosted, minimal dependencies, must handle partial failures gracefully, no external proprietary backends beyond Google APIs  
**Scale/Scope**: Single user/admin, 5-10 calendar sources, ~500 events per source, sync every 10-60 minutes

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Note**: Constitution file is currently a template. Assuming standard practices:
- Test-first development recommended
- Code should be maintainable and well-documented
- Keep dependencies minimal
- Follow Python best practices

**Status**: ✅ Proceeding - no blocking violations identified. Constitution should be defined for future features.

## Project Structure

### Documentation (this feature)

```text
specs/001-calendar-proxy-ui/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── calendar_source.py      # CalendarSource entity
│   │   ├── internal_event.py        # InternalEvent entity
│   │   ├── sync_status.py           # SyncStatus entity
│   │   └── config.py                # Configuration models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── google_calendar_provider.py    # Google Calendar source provider
│   │   ├── ics_provider.py                # ICS source provider
│   │   ├── event_normalizer.py            # Event normalization pipeline
│   │   ├── target_publisher.py            # Target calendar publisher
│   │   ├── sync_engine.py                 # Main sync orchestration
│   │   └── config_store.py                 # Configuration persistence
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py                        # FastAPI app
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── sources.py                 # Source CRUD endpoints
│   │   │   ├── sync.py                    # Sync control endpoints
│   │   │   ├── status.py                  # Status endpoints
│   │   │   └── health.py                  # Health check
│   │   └── dependencies.py                 # Shared dependencies
│   └── ui/
│       ├── static/                         # CSS, JS (if any)
│       └── templates/                      # HTML templates
│           ├── base.html
│           ├── dashboard.html
│           ├── sources.html
│           └── source_form.html
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_models.py
│   │   ├── test_providers.py
│   │   ├── test_normalizer.py
│   │   └── test_publisher.py
│   ├── integration/
│   │   ├── test_sync_engine.py
│   │   └── test_api.py
│   └── fixtures/
│       └── sample_events.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── config.yaml.example
```

**Structure Decision**: Web application structure (backend + simple UI) chosen because:
- FastAPI backend serves both REST API and HTML templates
- Simple server-side rendered UI keeps dependencies minimal
- Single container deployment simplifies operations
- Clear separation between models, services, and API layers

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations identified.

## Phase Completion Status

### Phase 0: Research ✅ Complete

**Output**: `research.md`

All technical decisions documented:
- Google Calendar API authentication (Service Account)
- ICS parsing library (icalendar)
- Recurring event expansion strategy
- Event ID generation (deterministic hashing)
- Timezone normalization approach
- FastAPI server-side rendering pattern
- Configuration storage (YAML with file watching)
- Error handling and partial failures
- Sync strategy (delete-and-recreate)
- Rate limiting and backoff

**Status**: All unknowns resolved, ready for design phase.

### Phase 1: Design & Contracts ✅ Complete

**Outputs**:
- `data-model.md` - Entity definitions, validation rules, relationships
- `contracts/api.yaml` - OpenAPI 3.0 schema for REST API
- `quickstart.md` - Setup and deployment guide
- Agent context updated (`.cursor/rules/specify-rules.mdc`)

**Design Artifacts**:
- **Data Model**: CalendarSource, InternalEvent, TargetCalendar, SyncStatus entities defined
- **API Contracts**: REST endpoints for sources CRUD, sync control, status monitoring
- **Project Structure**: Web application layout with backend API + simple UI

**Status**: Design complete, ready for task breakdown (`/speckit.tasks`).

### Phase 2: Task Breakdown

**Next Step**: Run `/speckit.tasks` to generate implementation tasks organized by user story.
