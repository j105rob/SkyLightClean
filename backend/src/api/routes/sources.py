"""Source management endpoints."""

import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError

from ...models.calendar_source import CalendarSource, SourceType
from ...services.config_store import ConfigStore
from ...services.sync_engine import SyncEngine

logger = logging.getLogger(__name__)

router = APIRouter()
ui_router = APIRouter()


def get_config_store() -> ConfigStore:
    """Dependency to get config store instance."""
    from pathlib import Path
    config_path = Path("config.yaml")
    return ConfigStore(config_path)


def get_sync_engine() -> Optional[SyncEngine]:
    """Dependency to get sync engine instance (if available)."""
    # This will be set up in main.py
    return None


# API Routes

@router.get("", response_model=List[CalendarSource])
async def list_sources(config_store: ConfigStore = Depends(get_config_store)):
    """List all calendar sources."""
    config = config_store.get_config()
    return config.sources


@router.get("/google/calendars")
async def list_google_calendars(
    config_store: ConfigStore = Depends(get_config_store)
):
    """List available Google Calendars for UI selection."""
    try:
        from ...services.google_calendar_provider import GoogleCalendarProvider
        from ...api.dependencies import get_google_service_account_file
        
        service_account_file = get_google_service_account_file()
        provider = GoogleCalendarProvider(str(service_account_file))
        service = provider._get_service()
        
        # List calendars
        calendar_list = service.calendarList().list().execute()
        calendars = []
        
        for item in calendar_list.get('items', []):
            calendars.append({
                "id": item.get('id'),
                "summary": item.get('summary'),
                "description": item.get('description', ''),
                "primary": item.get('primary', False)
            })
        
        return {"calendars": calendars}
        
    except Exception as e:
        logger.error(f"Error listing Google Calendars: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to list calendars: {str(e)}")


@router.post("", response_model=CalendarSource, status_code=201)
async def create_source(
    source: CalendarSource,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Create a new calendar source."""
    try:
        config_store.add_source(source)
        logger.info(f"Created source: {source.id}")
        return source
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating source: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{source_id}", response_model=CalendarSource)
async def get_source(
    source_id: str,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Get a specific source."""
    config = config_store.get_config()
    for source in config.sources:
        if source.id == source_id:
            return source
    raise HTTPException(status_code=404, detail=f"Source '{source_id}' not found")


@router.put("/{source_id}", response_model=CalendarSource)
async def update_source(
    source_id: str,
    source: CalendarSource,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Update a calendar source."""
    try:
        # Ensure ID matches
        if source.id != source_id:
            raise HTTPException(status_code=400, detail="Source ID mismatch")
        
        config_store.update_source(source_id, source)
        logger.info(f"Updated source: {source_id}")
        return source
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating source: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{source_id}", status_code=204)
async def delete_source(
    source_id: str,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Delete a calendar source."""
    try:
        config_store.delete_source(source_id)
        logger.info(f"Deleted source: {source_id}")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error deleting source: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# UI Routes

@ui_router.get("", response_class=HTMLResponse)
async def sources_list_page(
    request: Request,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Render sources list page."""
    from ...api import templates
    
    config = config_store.get_config()
    
    # Get sync status for per-source status display
    source_statuses = {}
    # TODO: Get from sync engine when available
    
    return templates.TemplateResponse(
        "sources.html",
        {
            "request": request,
            "sources": config.sources,
            "source_statuses": source_statuses
        }
    )


@ui_router.get("/new", response_class=HTMLResponse)
async def new_source_page(request: Request):
    """Render new source form."""
    from ...api import templates
    
    return templates.TemplateResponse(
        "source_form.html",
        {
            "request": request,
            "source": None,
            "errors": []
        }
    )


@ui_router.get("/{source_id}/edit", response_class=HTMLResponse)
async def edit_source_page(
    source_id: str,
    request: Request,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Render edit source form."""
    from ...api import templates
    
    config = config_store.get_config()
    source = None
    for s in config.sources:
        if s.id == source_id:
            source = s
            break
    
    if not source:
        raise HTTPException(status_code=404, detail=f"Source '{source_id}' not found")
    
    return templates.TemplateResponse(
        "source_form.html",
        {
            "request": request,
            "source": source,
            "errors": []
        }
    )


@ui_router.post("", response_class=RedirectResponse)
async def create_source_form(
    request: Request,
    id: str = Form(...),
    type: str = Form(...),
    calendar_id: Optional[str] = Form(None),
    url: Optional[str] = Form(None),
    display_name: str = Form(...),
    prefix_summary: str = Form(""),
    tags: str = Form(""),
    enabled: Optional[str] = Form(None),
    config_store: ConfigStore = Depends(get_config_store)
):
    """Handle source creation form submission."""
    errors = []
    
    # Validate type-specific fields
    if type == "google_calendar" and not calendar_id:
        errors.append("Calendar ID is required for Google Calendar sources")
    elif type == "ics" and not url:
        errors.append("URL is required for ICS sources")
    
    # Validate URL format
    if url and not url.startswith(("http://", "https://")):
        errors.append("URL must start with http:// or https://")
    
    if errors:
        from ...api import templates
        return templates.TemplateResponse(
            "source_form.html",
            {
                "request": request,
                "source": None,
                "errors": errors
            },
            status_code=400
        )
    
    # Parse tags
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    
    # Create source
    try:
        source = CalendarSource(
            id=id,
            type=SourceType(type),
            calendar_id=calendar_id if type == "google_calendar" else None,
            url=url if type == "ics" else None,
            display_name=display_name,
            prefix_summary=prefix_summary,
            tags=tag_list,
            enabled=enabled == "true"
        )
        
        config_store.add_source(source)
        return RedirectResponse(url="/sources", status_code=303)
        
    except ValidationError as e:
        errors = [str(err) for err in e.errors()]
        from ...api import templates
        return templates.TemplateResponse(
            "source_form.html",
            {
                "request": request,
                "source": None,
                "errors": errors
            },
            status_code=400
        )
    except ValueError as e:
        from ...api import templates
        return templates.TemplateResponse(
            "source_form.html",
            {
                "request": request,
                "source": None,
                "errors": [str(e)]
            },
            status_code=400
        )


@ui_router.post("/{source_id}/edit", response_class=RedirectResponse)
async def update_source_form(
    source_id: str,
    request: Request,
    type: str = Form(...),
    calendar_id: Optional[str] = Form(None),
    url: Optional[str] = Form(None),
    display_name: str = Form(...),
    prefix_summary: str = Form(""),
    tags: str = Form(""),
    enabled: Optional[str] = Form(None),
    config_store: ConfigStore = Depends(get_config_store)
):
    """Handle source update form submission."""
    errors = []
    
    # Validate type-specific fields
    if type == "google_calendar" and not calendar_id:
        errors.append("Calendar ID is required for Google Calendar sources")
    elif type == "ics" and not url:
        errors.append("URL is required for ICS sources")
    
    # Validate URL format
    if url and not url.startswith(("http://", "https://")):
        errors.append("URL must start with http:// or https://")
    
    if errors:
        # Get existing source for form
        config = config_store.get_config()
        source = None
        for s in config.sources:
            if s.id == source_id:
                source = s
                break
        
        from ...api import templates
        return templates.TemplateResponse(
            "source_form.html",
            {
                "request": request,
                "source": source,
                "errors": errors
            },
            status_code=400
        )
    
    # Parse tags
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    
    # Update source
    try:
        source = CalendarSource(
            id=source_id,
            type=SourceType(type),
            calendar_id=calendar_id if type == "google_calendar" else None,
            url=url if type == "ics" else None,
            display_name=display_name,
            prefix_summary=prefix_summary,
            tags=tag_list,
            enabled=enabled == "true"
        )
        
        config_store.update_source(source_id, source)
        return RedirectResponse(url="/sources", status_code=303)
        
    except ValidationError as e:
        errors = [str(err) for err in e.errors()]
        config = config_store.get_config()
        source = None
        for s in config.sources:
            if s.id == source_id:
                source = s
                break
        
        from ...api import templates
        return templates.TemplateResponse(
            "source_form.html",
            {
                "request": request,
                "source": source,
                "errors": errors
            },
            status_code=400
        )
    except ValueError as e:
        config = config_store.get_config()
        source = None
        for s in config.sources:
            if s.id == source_id:
                source = s
                break
        
        from ...api import templates
        return templates.TemplateResponse(
            "source_form.html",
            {
                "request": request,
                "source": source,
                "errors": [str(e)]
            },
            status_code=400
        )


@ui_router.post("/{source_id}/delete", response_class=RedirectResponse)
async def delete_source_form(
    source_id: str,
    config_store: ConfigStore = Depends(get_config_store)
):
    """Handle source deletion form submission."""
    try:
        config_store.delete_source(source_id)
        return RedirectResponse(url="/sources", status_code=303)
    except ValueError:
        # Source not found, redirect anyway
        return RedirectResponse(url="/sources", status_code=303)
