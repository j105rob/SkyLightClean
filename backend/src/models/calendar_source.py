"""CalendarSource model representing a configured calendar source."""

from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, model_validator


class SourceType(str, Enum):
    """Source type enumeration."""
    GOOGLE_CALENDAR = "google_calendar"
    ICS = "ics"


class CalendarSource(BaseModel):
    """Represents a configured source of calendar events."""
    
    id: str = Field(..., description="Unique identifier for the source")
    type: SourceType = Field(..., description="Source type")
    calendar_id: Optional[str] = Field(None, description="Google Calendar ID (required for google_calendar type)")
    url: Optional[str] = Field(None, description="ICS feed URL (required for ics type)")
    display_name: str = Field(..., description="Human-readable display name")
    enabled: bool = Field(True, description="Whether this source is active")
    prefix_summary: str = Field("", description="Prefix to prepend to event summaries")
    tags: List[str] = Field(default_factory=list, description="Tags to associate with events")
    
    @field_validator('id')
    @classmethod
    def validate_id(cls, v: str) -> str:
        """Validate source ID format."""
        if not v or not v.strip():
            raise ValueError("Source ID cannot be empty")
        # Allow alphanumeric, underscores, and hyphens
        if not all(c.isalnum() or c in ('_', '-') for c in v):
            raise ValueError("Source ID must contain only alphanumeric characters, underscores, or hyphens")
        return v
    
    @field_validator('url')
    @classmethod
    def validate_url(cls, v: Optional[str], info) -> Optional[str]:
        """Validate URL format if provided."""
        if v is not None:
            if not v.startswith(('http://', 'https://')):
                raise ValueError("URL must start with http:// or https://")
        return v
    
    @field_validator('display_name')
    @classmethod
    def validate_display_name(cls, v: str) -> str:
        """Validate display name is not empty."""
        if not v or not v.strip():
            raise ValueError("Display name cannot be empty")
        return v.strip()
    
    @model_validator(mode='after')
    def validate_type_specific_fields(self):
        """Validate type-specific required fields."""
        if self.type == SourceType.GOOGLE_CALENDAR:
            if not self.calendar_id:
                raise ValueError("calendar_id is required for google_calendar type")
            if self.url:
                raise ValueError("url must not be set for google_calendar type")
        elif self.type == SourceType.ICS:
            if not self.url:
                raise ValueError("url is required for ics type")
            if self.calendar_id:
                raise ValueError("calendar_id must not be set for ics type")
        return self

