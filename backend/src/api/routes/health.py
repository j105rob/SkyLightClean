"""Health check endpoint."""

from fastapi import APIRouter, Depends
from typing import Optional

from ...services.sync_engine import SyncEngine

router = APIRouter()


def get_sync_engine() -> Optional[SyncEngine]:
    """Get sync engine instance."""
    from ...api.routes.sync import get_sync_engine as _get_sync_engine
    return _get_sync_engine()


@router.get("/health")
async def get_health(sync_engine: Optional[SyncEngine] = Depends(get_sync_engine)):
    """Health check endpoint with sync status integration."""
    health_status = {
        "status": "ok",
        "service": "skylight-calendar-proxy"
    }
    
    if sync_engine:
        sync_status = sync_engine.get_status()
        health_status["sync"] = {
            "in_progress": sync_status.sync_in_progress,
            "last_sync_success": sync_status.last_sync_success,
            "last_sync_time": sync_status.last_sync_time.isoformat() if sync_status.last_sync_time else None
        }
    
    return health_status
