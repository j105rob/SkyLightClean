"""Sync engine orchestrating calendar synchronization."""

import logging
from datetime import datetime, timedelta
from typing import List, Optional
import asyncio

from ..models.calendar_source import CalendarSource
from ..models.internal_event import InternalEvent
from ..models.sync_status import SyncStatus, SourceSyncStatus
from ..models.config import AppConfig
from .config_store import ConfigStore
from .google_calendar_provider import GoogleCalendarProvider
from .ics_provider import ICSProvider
from .event_normalizer import EventNormalizer
from .target_publisher import TargetPublisher

logger = logging.getLogger(__name__)


class SyncEngine:
    """Orchestrates calendar synchronization."""
    
    def __init__(
        self,
        config_store: ConfigStore,
        google_provider: GoogleCalendarProvider,
        ics_provider: ICSProvider,
        normalizer: EventNormalizer,
        publisher: TargetPublisher
    ):
        """
        Initialize sync engine.
        
        Args:
            config_store: Configuration store instance
            google_provider: Google Calendar provider
            ics_provider: ICS provider
            normalizer: Event normalizer
            publisher: Target calendar publisher
        """
        self.config_store = config_store
        self.google_provider = google_provider
        self.ics_provider = ics_provider
        self.normalizer = normalizer
        self.publisher = publisher
        self._sync_status = SyncStatus(sync_in_progress=False)
    
    def get_status(self) -> SyncStatus:
        """Get current sync status."""
        return self._sync_status
    
    async def sync(self) -> SyncStatus:
        """
        Perform full synchronization.
        
        Returns:
            SyncStatus with results
        """
        logger.info("Starting sync operation")
        
        # Check if sync already in progress
        if self._sync_status.sync_in_progress:
            logger.warning("Sync already in progress, skipping")
            return self._sync_status
        
        # Update status
        self._sync_status.sync_in_progress = True
        self._sync_status.last_sync_error = None
        
        try:
            # Load configuration
            config = self.config_store.get_config()
            
            # Calculate time window
            import pytz
            default_tz = pytz.timezone(self.normalizer.default_tz_str)
            now = datetime.now(default_tz)
            window_start = now - timedelta(days=config.window_days_past)
            window_end = now + timedelta(days=config.window_days_future)
            
            logger.info(f"Sync window: {window_start} to {window_end}")
            
            # Get enabled sources
            enabled_sources = [s for s in config.sources if s.enabled]
            logger.info(f"Processing {len(enabled_sources)} enabled sources")
            
            # Fetch and normalize events from all sources
            all_events: List[InternalEvent] = []
            total_events_read = 0
            
            for source in enabled_sources:
                source_status = SourceSyncStatus(success=False, events_read=0)
                
                try:
                    logger.info(f"Processing source: {source.id} ({source.type.value})")
                    
                    if source.type.value == "google_calendar":
                        # Fetch from Google Calendar
                        raw_events = self.google_provider.get_events(source, window_start, window_end)
                        normalized = self.normalizer.normalize_events(
                            raw_events,
                            source,
                            'google_calendar'
                        )
                    elif source.type.value == "ics":
                        # Fetch from ICS feed
                        raw_events = await self.ics_provider.get_events(source, window_start, window_end)
                        normalized = self.normalizer.normalize_events(
                            raw_events,
                            source,
                            'ics'
                        )
                    else:
                        logger.warning(f"Unknown source type: {source.type.value}")
                        source_status.error = f"Unknown source type: {source.type.value}"
                        self._sync_status.source_statuses[source.id] = source_status
                        continue
                    
                    # Add to aggregated list
                    all_events.extend(normalized)
                    total_events_read += len(normalized)
                    
                    # Update source status
                    source_status.success = True
                    source_status.events_read = len(normalized)
                    logger.info(f"Source {source.id}: {len(normalized)} events")
                    
                except Exception as e:
                    logger.error(f"Error processing source {source.id}: {e}", exc_info=True)
                    source_status.error = str(e)
                    # Continue with other sources (partial failure handling)
                
                self._sync_status.source_statuses[source.id] = source_status
            
            # Publish all events to target calendar
            logger.info(f"Publishing {len(all_events)} events to target calendar")
            try:
                events_written = self.publisher.publish(all_events, window_start, window_end)
                
                # Update final status
                import pytz
                default_tz = pytz.timezone(self.normalizer.default_tz_str)
                self._sync_status.last_sync_time = datetime.now(default_tz)
                self._sync_status.last_sync_success = True
                self._sync_status.events_read_total = total_events_read
                self._sync_status.events_written_total = events_written
                
                logger.info(f"Sync completed successfully: {events_written} events written")
                
            except Exception as e:
                logger.error(f"Error publishing events: {e}", exc_info=True)
                self._sync_status.last_sync_success = False
                self._sync_status.last_sync_error = f"Failed to publish events: {str(e)}"
                raise
            
        except Exception as e:
            logger.error(f"Sync failed: {e}", exc_info=True)
            self._sync_status.last_sync_success = False
            self._sync_status.last_sync_error = str(e)
        
        finally:
            self._sync_status.sync_in_progress = False
        
        return self._sync_status

