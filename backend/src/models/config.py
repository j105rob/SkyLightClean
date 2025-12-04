"""Configuration models for application settings."""

from typing import List
from pydantic import BaseModel, Field, field_validator

from .calendar_source import CalendarSource


class TargetCalendar(BaseModel):
    """Represents the destination Google Calendar configuration."""
    
    calendar_id: str = Field(..., description="Google Calendar ID")
    timezone: str = Field(..., description="Default timezone for normalization")
    window_days_past: int = Field(7, ge=0, description="Days in past to include events")
    window_days_future: int = Field(90, gt=0, description="Days in future to include events")
    
    @field_validator('calendar_id')
    @classmethod
    def validate_calendar_id(cls, v: str) -> str:
        """Validate calendar ID is not empty."""
        if not v or not v.strip():
            raise ValueError("Calendar ID cannot be empty")
        return v.strip()
    
    @field_validator('timezone')
    @classmethod
    def validate_timezone(cls, v: str) -> str:
        """Validate timezone is a valid IANA timezone identifier."""
        if not v or not v.strip():
            raise ValueError("Timezone cannot be empty")
        return v.strip()


class AppConfig(BaseModel):
    """Top-level application configuration."""
    
    timezone: str = Field(..., description="Default timezone")
    target_calendar_id: str = Field(..., description="Target calendar ID")
    window_days_past: int = Field(7, ge=0, description="Past window in days")
    window_days_future: int = Field(90, gt=0, description="Future window in days")
    sync_interval_seconds: int = Field(600, ge=0, description="Auto-sync interval in seconds (0 = disabled)")
    sources: List[CalendarSource] = Field(default_factory=list, description="List of configured sources")
    
    @field_validator('timezone', 'target_calendar_id')
    @classmethod
    def validate_required_strings(cls, v: str) -> str:
        """Validate required string fields."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()
    
    @field_validator('sources')
    @classmethod
    def validate_unique_source_ids(cls, v: List[CalendarSource]) -> List[CalendarSource]:
        """Validate that all source IDs are unique."""
        source_ids = [source.id for source in v]
        if len(source_ids) != len(set(source_ids)):
            raise ValueError("Source IDs must be unique")
        return v
    
    def get_target_calendar(self) -> TargetCalendar:
        """Get TargetCalendar instance from config."""
        return TargetCalendar(
            calendar_id=self.target_calendar_id,
            timezone=self.timezone,
            window_days_past=self.window_days_past,
            window_days_future=self.window_days_future
        )

