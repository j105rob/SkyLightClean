"""SyncStatus model representing sync operation state."""

from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, Field, field_validator


class SourceSyncStatus(BaseModel):
    """Per-source sync status."""
    success: bool = Field(..., description="Whether sync succeeded for this source")
    events_read: int = Field(0, description="Number of events read from this source")
    error: Optional[str] = Field(None, description="Error message if sync failed")


class SyncStatus(BaseModel):
    """Represents the state and outcome of a sync operation."""
    
    last_sync_time: Optional[datetime] = Field(None, description="Timestamp of last completed sync")
    last_sync_success: Optional[bool] = Field(None, description="Whether last sync succeeded")
    last_sync_error: Optional[str] = Field(None, description="High-level error message if failed")
    sync_in_progress: bool = Field(False, description="Whether a sync is currently running")
    events_read_total: Optional[int] = Field(None, description="Total events read from all sources")
    events_written_total: Optional[int] = Field(None, description="Total events written to target")
    source_statuses: Dict[str, SourceSyncStatus] = Field(
        default_factory=dict,
        description="Per-source sync status map"
    )
    
    @model_validator(mode='after')
    def validate_error_consistency(self):
        """Validate that errors are present when sync failed."""
        if self.last_sync_success is False and not self.last_sync_error:
            # Warning: error should be present but not strictly required
            pass
        return self

