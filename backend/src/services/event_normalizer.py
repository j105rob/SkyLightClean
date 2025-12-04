"""Event normalization pipeline for processing calendar events."""

import hashlib
import logging
from datetime import datetime, date, timedelta
from typing import List, Optional
import pytz
from dateutil import rrule
from dateutil.rrule import rrulestr

from ..models.calendar_source import CalendarSource
from ..models.internal_event import InternalEvent

logger = logging.getLogger(__name__)


class EventNormalizer:
    """Normalizes calendar events into internal format."""
    
    def __init__(self, default_timezone: str):
        """
        Initialize event normalizer.
        
        Args:
            default_timezone: IANA timezone identifier for normalization
        """
        self.default_timezone = pytz.timezone(default_timezone)
        self.default_tz_str = default_timezone
    
    def generate_event_id(
        self,
        source_id: str,
        source_event_id: str,
        start: datetime | date
    ) -> str:
        """
        Generate deterministic event ID.
        
        Args:
            source_id: Calendar source ID
            source_event_id: Original event ID from source
            start: Event start time
            
        Returns:
            Deterministic hash-based event ID (first 32 chars)
        """
        if isinstance(start, datetime):
            start_iso = start.isoformat()
        else:
            start_iso = start.isoformat()
        
        hash_input = f"{source_id}:{source_event_id}:{start_iso}"
        event_id = hashlib.sha256(hash_input.encode()).hexdigest()[:32]
        return event_id
    
    def normalize_timezone(
        self,
        dt: datetime,
        source_timezone: Optional[str] = None
    ) -> datetime:
        """
        Normalize datetime to default timezone.
        
        Args:
            dt: Datetime to normalize
            source_timezone: Source timezone (if known)
            
        Returns:
            Datetime normalized to default timezone
        """
        if dt.tzinfo is None:
            # Assume UTC if no timezone info
            if source_timezone:
                source_tz = pytz.timezone(source_timezone)
                dt = source_tz.localize(dt)
            else:
                dt = pytz.UTC.localize(dt)
        
        # Convert to default timezone
        normalized = dt.astimezone(self.default_timezone)
        return normalized
    
    def sanitize_event(self, event_data: dict) -> dict:
        """
        Strip problematic fields from event data.
        
        Args:
            event_data: Raw event dictionary
            
        Returns:
            Sanitized event dictionary
        """
        sanitized = event_data.copy()
        
        # Remove attachments
        sanitized.pop('attachments', None)
        
        # Remove conferencing details
        sanitized.pop('conferenceData', None)
        sanitized.pop('hangoutLink', None)
        
        # Remove attendee lists (optional - can be kept if needed)
        sanitized.pop('attendees', None)
        
        # Remove organizer metadata
        sanitized.pop('organizer', None)
        
        # Keep only essential fields: summary, description, start, end, location
        return sanitized
    
    def expand_recurring_events(
        self,
        event: dict,
        start_window: datetime,
        end_window: datetime
    ) -> List[dict]:
        """
        Expand recurring events into explicit instances.
        
        Args:
            event: Google Calendar event with recurrence
            start_window: Start of time window
            end_window: End of time window
            
        Returns:
            List of expanded event instances
        """
        if 'recurrence' not in event:
            return [event]
        
        instances = []
        start_dt = datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00'))
        
        # Parse RRULE
        rrule_str = None
        for rec in event.get('recurrence', []):
            if rec.startswith('RRULE:'):
                rrule_str = rec[6:]  # Remove 'RRULE:' prefix
                break
        
        if not rrule_str:
            return [event]
        
        try:
            # Generate instances using dateutil
            rule = rrulestr(rrule_str, dtstart=start_dt)
            for dt in rule.between(start_window, end_window, inc=True):
                instance = event.copy()
                instance['id'] = f"{event['id']}_{dt.isoformat()}"
                instance['start']['dateTime'] = dt.isoformat()
                # Adjust end time by same duration
                if 'end' in event and 'dateTime' in event['end']:
                    original_end = datetime.fromisoformat(event['end']['dateTime'].replace('Z', '+00:00'))
                    duration = original_end - start_dt
                    instance['end']['dateTime'] = (dt + duration).isoformat()
                instances.append(instance)
        except Exception as e:
            logger.warning(f"Error expanding recurring event {event.get('id')}: {e}")
            # Fallback to original event
            instances = [event]
        
        return instances
    
    def normalize_google_event(
        self,
        event: dict,
        source: CalendarSource
    ) -> Optional[InternalEvent]:
        """
        Normalize Google Calendar event to InternalEvent.
        
        Args:
            event: Raw Google Calendar event dictionary
            source: Calendar source configuration
            
        Returns:
            Normalized InternalEvent or None if invalid
        """
        try:
            # Extract event data
            event_id = event.get('id', '')
            summary = event.get('summary', 'No Title')
            description = event.get('description', '')
            location = event.get('location', '')
            
            # Handle start/end times
            start_data = event.get('start', {})
            end_data = event.get('end', {})
            
            all_day = 'date' in start_data
            if all_day:
                start_dt = datetime.fromisoformat(start_data['date']).date()
                end_dt = datetime.fromisoformat(end_data['date']).date()
            else:
                start_str = start_data.get('dateTime', '')
                end_str = end_data.get('dateTime', '')
                start_dt = datetime.fromisoformat(start_str.replace('Z', '+00:00'))
                end_dt = datetime.fromisoformat(end_str.replace('Z', '+00:00'))
                
                # Normalize timezone
                start_dt = self.normalize_timezone(start_dt)
                end_dt = self.normalize_timezone(end_dt)
            
            # Generate internal event ID
            internal_id = self.generate_event_id(source.id, event_id, start_dt)
            
            # Apply prefix
            if source.prefix_summary:
                summary = f"{source.prefix_summary}{summary}"
            
            # Create InternalEvent
            internal_event = InternalEvent(
                id=internal_id,
                source_id=source.id,
                source_event_id=event_id,
                summary=summary,
                description=description,
                start=start_dt,
                end=end_dt,
                all_day=all_day,
                timezone=self.default_tz_str,
                location=location if location else None,
                tags=source.tags.copy(),
                raw=event  # Store raw for debugging
            )
            
            return internal_event
            
        except Exception as e:
            logger.error(f"Error normalizing Google event: {e}", exc_info=True)
            return None
    
    def normalize_ics_event(
        self,
        event,
        source: CalendarSource
    ) -> Optional[InternalEvent]:
        """
        Normalize ICS event to InternalEvent.
        
        Args:
            event: icalendar Event object
            source: Calendar source configuration
            
        Returns:
            Normalized InternalEvent or None if invalid
        """
        try:
            # Extract event data
            event_id = str(event.get('uid', ''))
            summary = str(event.get('summary', 'No Title'))
            description = str(event.get('description', '')) if event.get('description') else None
            location = str(event.get('location', '')) if event.get('location') else None
            
            # Handle start/end times
            dtstart = event.get('dtstart')
            dtend = event.get('dtend') or event.get('dtstart')  # Fallback to start if no end
            
            if not dtstart:
                logger.warning(f"ICS event missing dtstart: {event_id}")
                return None
            
            start_dt = dtstart.dt
            end_dt = dtend.dt if dtend else start_dt
            
            all_day = isinstance(start_dt, date) and not isinstance(start_dt, datetime)
            
            if not all_day:
                # Normalize timezone for timed events
                if isinstance(start_dt, datetime):
                    start_dt = self.normalize_timezone(start_dt)
                if isinstance(end_dt, datetime):
                    end_dt = self.normalize_timezone(end_dt)
            
            # Generate internal event ID
            internal_id = self.generate_event_id(source.id, event_id, start_dt)
            
            # Apply prefix
            if source.prefix_summary:
                summary = f"{source.prefix_summary}{summary}"
            
            # Create InternalEvent
            internal_event = InternalEvent(
                id=internal_id,
                source_id=source.id,
                source_event_id=event_id,
                summary=summary,
                description=description,
                start=start_dt,
                end=end_dt,
                all_day=all_day,
                timezone=self.default_tz_str,
                location=location,
                tags=source.tags.copy(),
                raw=None  # ICS events don't store raw dict
            )
            
            return internal_event
            
        except Exception as e:
            logger.error(f"Error normalizing ICS event: {e}", exc_info=True)
            return None
    
    def normalize_events(
        self,
        events: List[dict | object],
        source: CalendarSource,
        source_type: str
    ) -> List[InternalEvent]:
        """
        Normalize a list of events from a source.
        
        Args:
            events: List of raw events (Google Calendar dicts or ICS Event objects)
            source: Calendar source configuration
            source_type: 'google_calendar' or 'ics'
            
        Returns:
            List of normalized InternalEvent objects
        """
        normalized = []
        
        for event in events:
            if source_type == 'google_calendar':
                internal_event = self.normalize_google_event(event, source)
            elif source_type == 'ics':
                internal_event = self.normalize_ics_event(event, source)
            else:
                logger.warning(f"Unknown source type: {source_type}")
                continue
            
            if internal_event:
                normalized.append(internal_event)
        
        logger.info(f"Normalized {len(normalized)} events from source {source.id}")
        return normalized

