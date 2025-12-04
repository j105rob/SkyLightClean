"""Automatic sync scheduler."""

import logging
import asyncio
from typing import Optional

from .sync_engine import SyncEngine

logger = logging.getLogger(__name__)


class SyncScheduler:
    """Schedules automatic syncs at configured intervals."""
    
    def __init__(self, sync_engine: SyncEngine, interval_seconds: int):
        """
        Initialize sync scheduler.
        
        Args:
            sync_engine: Sync engine instance
            interval_seconds: Sync interval in seconds (0 = disabled)
        """
        self.sync_engine = sync_engine
        self.interval_seconds = interval_seconds
        self._task: Optional[asyncio.Task] = None
        self._running = False
    
    def start(self):
        """Start the scheduler."""
        if self.interval_seconds <= 0:
            logger.info("Sync scheduler disabled (interval = 0)")
            return
        
        if self._running:
            logger.warning("Scheduler already running")
            return
        
        self._running = True
        self._task = asyncio.create_task(self._schedule_loop())
        logger.info(f"Sync scheduler started with interval: {self.interval_seconds}s")
    
    def stop(self):
        """Stop the scheduler."""
        if not self._running:
            return
        
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                asyncio.get_event_loop().run_until_complete(self._task)
            except asyncio.CancelledError:
                pass
        logger.info("Sync scheduler stopped")
    
    async def _schedule_loop(self):
        """Main scheduler loop."""
        while self._running:
            try:
                await asyncio.sleep(self.interval_seconds)
                if self._running:
                    logger.info("Automatic sync triggered by scheduler")
                    await self.sync_engine.sync()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in scheduled sync: {e}", exc_info=True)

