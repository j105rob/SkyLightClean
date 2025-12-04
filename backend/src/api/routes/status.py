"""Status and dashboard endpoints."""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse

from ...models.sync_status import SyncStatus
from ...services.config_store import ConfigStore
from ...services.sync_engine import SyncEngine

logger = logging.getLogger(__name__)

router = APIRouter()
ui_router = APIRouter()

# Global sync engine instance (will be set in main.py)
_sync_engine: Optional[SyncEngine] = None


def set_sync_engine(engine: SyncEngine):
    """Set the global sync engine instance."""
    global _sync_engine
    _sync_engine = engine


def get_sync_engine() -> Optional[SyncEngine]:
    """Get sync engine instance."""
    return _sync_engine


def get_config_store() -> ConfigStore:
    """Dependency to get config store instance."""
    from pathlib import Path
    config_path = Path("config.yaml")
    return ConfigStore(config_path)


# API Routes

@router.get("/status", response_model=SyncStatus)
async def get_status(
    sync_engine: Optional[SyncEngine] = Depends(get_sync_engine)
):
    """Get sync status."""
    if sync_engine:
        return sync_engine.get_status()
    else:
        # Return default status if sync engine not initialized
        return SyncStatus(sync_in_progress=False)


@router.get("/config")
async def get_config_summary(
    config_store: ConfigStore = Depends(get_config_store)
):
    """Get configuration summary (with secrets redacted)."""
    config = config_store.get_config()
    return {
        "timezone": config.timezone,
        "target_calendar_id": config.target_calendar_id,
        "window_days_past": config.window_days_past,
        "window_days_future": config.window_days_future,
        "sync_interval_seconds": config.sync_interval_seconds
    }


# UI Routes

@ui_router.get("/dashboard", response_class=HTMLResponse)
@ui_router.get("/", response_class=HTMLResponse)
async def dashboard_page(
    request: Request,
    config_store: ConfigStore = Depends(get_config_store),
    sync_engine: Optional[SyncEngine] = Depends(get_sync_engine)
):
    """Render dashboard page."""
    from ...api import templates
    
    config = config_store.get_config()
    
    # Get sync status
    if sync_engine:
        sync_status = sync_engine.get_status()
        source_statuses = sync_status.source_statuses
    else:
        sync_status = SyncStatus(sync_in_progress=False)
        source_statuses = {}
    
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "config": config,
            "sync_status": sync_status,
            "sources": config.sources,
            "source_statuses": source_statuses
        }
    )
