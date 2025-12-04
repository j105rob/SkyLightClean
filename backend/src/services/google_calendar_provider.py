"""Google Calendar provider for fetching events from Google Calendar API."""

import logging
from datetime import datetime, timezone
from typing import List, Optional
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from ..models.calendar_source import CalendarSource
from ..models.internal_event import InternalEvent

logger = logging.getLogger(__name__)


class GoogleCalendarProvider:
    """Provider for fetching events from Google Calendar."""
    
    def __init__(self, service_account_file: str):
        """
        Initialize Google Calendar provider.
        
        Args:
            service_account_file: Path to service account JSON key file
        """
        self.service_account_file = service_account_file
        self._service = None
    
    def _get_service(self):
        """Get or create Google Calendar API service."""
        if self._service is None:
            credentials = service_account.Credentials.from_service_account_file(
                self.service_account_file,
                scopes=[
                    'https://www.googleapis.com/auth/calendar.readonly',
                    'https://www.googleapis.com/auth/calendar'
                ]
            )
            self._service = build('calendar', 'v3', credentials=credentials)
        return self._service
    
    def get_events(
        self,
        source: CalendarSource,
        start: datetime,
        end: datetime
    ) -> List[dict]:
        """
        Fetch events from Google Calendar.
        
        Args:
            source: Calendar source configuration
            start: Start datetime for event query
            end: End datetime for event query
            
        Returns:
            List of raw Google Calendar event dictionaries
            
        Raises:
            HttpError: If API call fails
            ValueError: If source type is not google_calendar
        """
        if source.type.value != "google_calendar":
            raise ValueError(f"Source type must be google_calendar, got {source.type}")
        
        if not source.calendar_id:
            raise ValueError("calendar_id is required for Google Calendar source")
        
        logger.info(f"Fetching events from Google Calendar: {source.calendar_id} ({start} to {end})")
        
        service = self._get_service()
        calendar_id = source.calendar_id
        
        try:
            # Convert datetime to RFC3339 format
            time_min = start.isoformat() + 'Z' if start.tzinfo is None else start.isoformat()
            time_max = end.isoformat() + 'Z' if end.tzinfo is None else end.isoformat()
            
            events_result = service.events().list(
                calendarId=calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,  # Expand recurring events
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            logger.info(f"Fetched {len(events)} events from Google Calendar: {source.calendar_id}")
            return events
            
        except HttpError as e:
            logger.error(f"Error fetching Google Calendar events: {e}", exc_info=True)
            raise

