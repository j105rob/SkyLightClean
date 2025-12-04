"""Sync control endpoints."""

import logging
import asyncio
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks

from ...services.sync_engine import SyncEngine

logger = logging.getLogger(__name__)

router = APIRouter()

# Global sync engine instance (will be set in main.py)
_sync_engine: Optional[SyncEngine] = None


def set_sync_engine(engine: SyncEngine):
    """Set the global sync engine instance."""
    global _sync_engine
    _sync_engine = engine


def get_sync_engine() -> Optional[SyncEngine]:
    """Get sync engine instance."""
    return _sync_engine


async def run_sync_background(sync_engine: SyncEngine):
    """Run sync in background."""
    try:
        await sync_engine.sync()
    except Exception as e:
        logger.error(f"Background sync failed: {e}", exc_info=True)


@router.post("")
async def trigger_sync(
    background_tasks: BackgroundTasks,
    sync_engine: Optional[SyncEngine] = Depends(get_sync_engine)
):
    """Trigger a manual sync."""
    if not sync_engine:
        raise HTTPException(
            status_code=503,
            detail="Sync engine not initialized"
        )
    
    # Check if sync already in progress
    status = sync_engine.get_status()
    if status.sync_in_progress:
        raise HTTPException(
            status_code=409,
            detail="Sync already in progress"
        )
    
    # Trigger sync in background
    background_tasks.add_task(run_sync_background, sync_engine)
    
    logger.info("Manual sync triggered")
    return {
        "message": "Sync started",
        "status": "accepted"
    }
