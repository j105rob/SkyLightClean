"""ICS provider for fetching events from ICS/iCal feeds."""

import logging
from datetime import datetime
from typing import List
import httpx
from icalendar import Calendar, Event

from ..models.calendar_source import CalendarSource

logger = logging.getLogger(__name__)


class ICSProvider:
    """Provider for fetching events from ICS/iCal feeds."""
    
    def __init__(self, timeout: int = 30):
        """
        Initialize ICS provider.
        
        Args:
            timeout: HTTP request timeout in seconds
        """
        self.timeout = timeout
    
    async def get_events(
        self,
        source: CalendarSource,
        start: datetime,
        end: datetime
    ) -> List[Event]:
        """
        Fetch events from ICS feed.
        
        Args:
            source: Calendar source configuration
            start: Start datetime for event filtering
            end: End datetime for event filtering
            
        Returns:
            List of icalendar Event objects
            
        Raises:
            ValueError: If source type is not ics
            httpx.HTTPError: If HTTP request fails
        """
        if source.type.value != "ics":
            raise ValueError(f"Source type must be ics, got {source.type}")
        
        if not source.url:
            raise ValueError("url is required for ICS source")
        
        logger.info(f"Fetching events from ICS feed: {source.url} ({start} to {end})")
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(source.url)
                response.raise_for_status()
                
                # Parse ICS content
                calendar = Calendar.from_ical(response.text)
                
                # Extract events
                events = []
                for component in calendar.walk('VEVENT'):
                    if isinstance(component, Event):
                        # Filter by date range
                        event_start = component.get('dtstart')
                        if event_start:
                            dt = event_start.dt
                            if isinstance(dt, datetime):
                                if start <= dt <= end:
                                    events.append(component)
                            else:
                                # All-day event (date object)
                                if start.date() <= dt <= end.date():
                                    events.append(component)
                
                logger.info(f"Fetched {len(events)} events from ICS feed: {source.url}")
                return events
                
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching ICS feed {source.url}: {e}", exc_info=True)
            raise
        except Exception as e:
            logger.error(f"Error parsing ICS feed {source.url}: {e}", exc_info=True)
            raise

