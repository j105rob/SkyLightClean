"""InternalEvent model representing a normalized calendar event."""

from datetime import datetime, date
from typing import Optional, List, Any
from pydantic import BaseModel, Field, field_validator


class InternalEvent(BaseModel):
    """Represents a normalized calendar event in the system's internal format."""
    
    id: str = Field(..., description="Internal event ID (deterministic hash)")
    source_id: str = Field(..., description="Reference to CalendarSource.id")
    source_event_id: str = Field(..., description="Original event ID from source")
    summary: str = Field(..., description="Event title/summary (may include prefix)")
    description: Optional[str] = Field(None, description="Event description (sanitized)")
    start: datetime | date = Field(..., description="Event start time (normalized)")
    end: datetime | date = Field(..., description="Event end time (normalized)")
    all_day: bool = Field(False, description="Whether this is an all-day event")
    timezone: str = Field(..., description="Normalized timezone (e.g., 'America/New_York')")
    location: Optional[str] = Field(None, description="Event location")
    tags: List[str] = Field(default_factory=list, description="Tags from source configuration")
    raw: Optional[dict[str, Any]] = Field(None, description="Raw source event data (for debugging only)")
    
    @field_validator('summary')
    @classmethod
    def validate_summary(cls, v: str) -> str:
        """Validate summary is not empty."""
        if not v or not v.strip():
            raise ValueError("Summary cannot be empty")
        return v.strip()
    
    @field_validator('timezone')
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        """Validate timezone is a valid IANA timezone identifier."""
        # Basic validation - could be enhanced with pytz.all_timezones check
        if not v or not v.strip():
            raise ValueError("Timezone cannot be empty")
        return v.strip()
    
    @model_validator(mode='after')
    def validate_datetime_consistency(self):
        """Validate datetime consistency."""
        # Ensure all_day events use date objects
        if self.all_day:
            if isinstance(self.start, datetime):
                self.start = self.start.date()
            if isinstance(self.end, datetime):
                self.end = self.end.date()
        else:
            # Ensure timed events use datetime objects
            if isinstance(self.start, date) and not isinstance(self.start, datetime):
                raise ValueError("Timed events must use datetime objects, not date")
            if isinstance(self.end, date) and not isinstance(self.end, datetime):
                raise ValueError("Timed events must use datetime objects, not date")
        
        # Validate start <= end
        if self.start > self.end:
            raise ValueError("Start time must be before or equal to end time")
        
        return self

