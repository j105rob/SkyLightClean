"""CLI command for manual sync trigger."""

import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.services.config_store import ConfigStore
from src.services.google_calendar_provider import GoogleCalendarProvider
from src.services.ics_provider import ICSProvider
from src.services.event_normalizer import EventNormalizer
from src.services.target_publisher import TargetPublisher
from src.services.sync_engine import SyncEngine
from src.api.dependencies import (
    get_google_service_account_file,
    get_target_calendar_id,
    get_default_timezone
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Main CLI entry point."""
    try:
        # Load configuration
        config_path = Path("config.yaml")
        if not config_path.exists():
            logger.error(f"Config file not found: {config_path}")
            sys.exit(1)
        
        config_store = ConfigStore(config_path)
        config = config_store.load()
        
        # Initialize providers
        service_account_file = get_google_service_account_file()
        target_calendar_id = get_target_calendar_id()
        default_timezone = get_default_timezone()
        
        google_provider = GoogleCalendarProvider(str(service_account_file))
        ics_provider = ICSProvider()
        normalizer = EventNormalizer(default_timezone)
        publisher = TargetPublisher(str(service_account_file), target_calendar_id)
        
        # Create sync engine
        sync_engine = SyncEngine(
            config_store,
            google_provider,
            ics_provider,
            normalizer,
            publisher
        )
        
        # Run sync
        logger.info("Starting manual sync...")
        status = await sync_engine.sync()
        
        if status.last_sync_success:
            logger.info("Sync completed successfully!")
            logger.info(f"Events read: {status.events_read_total}")
            logger.info(f"Events written: {status.events_written_total}")
            sys.exit(0)
        else:
            logger.error(f"Sync failed: {status.last_sync_error}")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())

