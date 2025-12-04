"""Target calendar publisher for writing events to Google Calendar."""

import logging
from datetime import datetime, timedelta
from typing import List
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from ..models.internal_event import InternalEvent

logger = logging.getLogger(__name__)


class TargetPublisher:
    """Publishes events to target Google Calendar."""
    
    def __init__(self, service_account_file: str, target_calendar_id: str):
        """
        Initialize target publisher.
        
        Args:
            service_account_file: Path to service account JSON key file
            target_calendar_id: Google Calendar ID for target calendar
        """
        self.service_account_file = service_account_file
        self.target_calendar_id = target_calendar_id
        self._service = None
    
    def _get_service(self):
        """Get or create Google Calendar API service."""
        if self._service is None:
            credentials = service_account.Credentials.from_service_account_file(
                self.service_account_file,
                scopes=['https://www.googleapis.com/auth/calendar']
            )
            self._service = build('calendar', 'v3', credentials=credentials)
        return self._service
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def _delete_event(self, event_id: str):
        """Delete an event with retry logic."""
        service = self._get_service()
        try:
            service.events().delete(
                calendarId=self.target_calendar_id,
                eventId=event_id
            ).execute()
        except HttpError as e:
            if e.resp.status == 404:
                # Event already deleted, ignore
                logger.debug(f"Event {event_id} not found (already deleted)")
            else:
                raise
    
    def _delete_events_in_window(self, start: datetime, end: datetime):
        """
        Delete all events in time window from target calendar.
        
        Args:
            start: Start of time window
            end: End of time window
        """
        logger.info(f"Deleting events in window {start} to {end}")
        service = self._get_service()
        
        time_min = start.isoformat() + 'Z' if start.tzinfo is None else start.isoformat()
        time_max = end.isoformat() + 'Z' if end.tzinfo is None else end.isoformat()
        
        try:
            page_token = None
            deleted_count = 0
            
            while True:
                events_result = service.events().list(
                    calendarId=self.target_calendar_id,
                    timeMin=time_min,
                    timeMax=time_max,
                    pageToken=page_token
                ).execute()
                
                events = events_result.get('items', [])
                for event in events:
                    try:
                        self._delete_event(event['id'])
                        deleted_count += 1
                    except Exception as e:
                        logger.warning(f"Failed to delete event {event.get('id')}: {e}")
                
                page_token = events_result.get('nextPageToken')
                if not page_token:
                    break
            
            logger.info(f"Deleted {deleted_count} events from target calendar")
            
        except HttpError as e:
            logger.error(f"Error deleting events: {e}", exc_info=True)
            raise
    
    def _event_to_google_format(self, event: InternalEvent) -> dict:
        """
        Convert InternalEvent to Google Calendar API format.
        
        Args:
            event: Internal event to convert
            
        Returns:
            Google Calendar event dictionary
        """
        google_event = {
            'summary': event.summary,
            'description': event.description or '',
            'location': event.location or '',
        }
        
        if event.all_day:
            google_event['start'] = {'date': event.start.isoformat()}
            google_event['end'] = {'date': event.end.isoformat()}
        else:
            # Ensure datetime is timezone-aware
            start_dt = event.start
            end_dt = event.end
            if isinstance(start_dt, datetime) and start_dt.tzinfo is None:
                import pytz
                tz = pytz.timezone(event.timezone)
                start_dt = tz.localize(start_dt)
            if isinstance(end_dt, datetime) and end_dt.tzinfo is None:
                import pytz
                tz = pytz.timezone(event.timezone)
                end_dt = tz.localize(end_dt)
            
            google_event['start'] = {'dateTime': start_dt.isoformat()}
            google_event['end'] = {'dateTime': end_dt.isoformat()}
        
        return google_event
    
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def _insert_event(self, event: InternalEvent):
        """Insert an event with retry logic."""
        service = self._get_service()
        google_event = self._event_to_google_format(event)
        
        try:
            service.events().insert(
                calendarId=self.target_calendar_id,
                body=google_event
            ).execute()
        except HttpError as e:
            logger.error(f"Error inserting event {event.id}: {e}", exc_info=True)
            raise
    
    def publish(
        self,
        events: List[InternalEvent],
        window_start: datetime,
        window_end: datetime
    ) -> int:
        """
        Publish events to target calendar using delete-and-recreate strategy.
        
        Args:
            events: List of normalized events to publish
            window_start: Start of time window
            window_end: End of time window
            
        Returns:
            Number of events successfully published
        """
        logger.info(f"Publishing {len(events)} events to target calendar")
        
        try:
            # Step 1: Delete all existing events in window
            self._delete_events_in_window(window_start, window_end)
            
            # Step 2: Insert all new events
            published_count = 0
            for event in events:
                try:
                    self._insert_event(event)
                    published_count += 1
                except Exception as e:
                    logger.error(f"Failed to publish event {event.id}: {e}", exc_info=True)
                    # Continue with other events
            
            logger.info(f"Successfully published {published_count}/{len(events)} events")
            return published_count
            
        except Exception as e:
            logger.error(f"Error publishing events: {e}", exc_info=True)
            raise

