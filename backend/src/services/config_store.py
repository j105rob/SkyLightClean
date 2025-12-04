"""Configuration store for loading and saving YAML configuration."""

import logging
import threading
from pathlib import Path
from typing import Optional
import yaml
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from ..models.config import AppConfig
from ..models.calendar_source import CalendarSource

logger = logging.getLogger(__name__)


class ConfigFileHandler(FileSystemEventHandler):
    """File system event handler for config file changes."""
    
    def __init__(self, config_store: 'ConfigStore'):
        self.config_store = config_store
    
    def on_modified(self, event):
        """Handle config file modification."""
        if event.src_path == str(self.config_store.config_path):
            logger.info(f"Config file changed: {event.src_path}")
            try:
                self.config_store.reload()
            except Exception as e:
                logger.error(f"Failed to reload config: {e}", exc_info=True)


class ConfigStore:
    """Manages loading and saving of YAML configuration with file watching."""
    
    def __init__(self, config_path: str | Path):
        self.config_path = Path(config_path)
        self._config: Optional[AppConfig] = None
        self._lock = threading.Lock()
        self._observer: Optional[Observer] = None
    
    def load(self) -> AppConfig:
        """Load configuration from YAML file."""
        with self._lock:
            if not self.config_path.exists():
                raise FileNotFoundError(f"Config file not found: {self.config_path}")
            
            logger.info(f"Loading config from {self.config_path}")
            with open(self.config_path, 'r') as f:
                data = yaml.safe_load(f)
            
            if not data:
                raise ValueError("Config file is empty")
            
            self._config = AppConfig(**data)
            logger.info(f"Loaded {len(self._config.sources)} sources")
            return self._config
    
    def reload(self) -> AppConfig:
        """Reload configuration from file."""
        return self.load()
    
    def get_config(self) -> AppConfig:
        """Get current configuration (loads if not already loaded)."""
        if self._config is None:
            return self.load()
        return self._config
    
    def save(self, config: AppConfig) -> None:
        """Save configuration to YAML file."""
        with self._lock:
            logger.info(f"Saving config to {self.config_path}")
            
            # Convert to dict for YAML serialization
            config_dict = config.model_dump(mode='json')
            
            with open(self.config_path, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)
            
            self._config = config
            logger.info("Config saved successfully")
    
    def add_source(self, source: CalendarSource) -> None:
        """Add a new source to configuration."""
        config = self.get_config()
        # Check for duplicate ID
        if any(s.id == source.id for s in config.sources):
            raise ValueError(f"Source with ID '{source.id}' already exists")
        
        config.sources.append(source)
        self.save(config)
    
    def update_source(self, source_id: str, source: CalendarSource) -> None:
        """Update an existing source."""
        config = self.get_config()
        for i, s in enumerate(config.sources):
            if s.id == source_id:
                config.sources[i] = source
                self.save(config)
                return
        raise ValueError(f"Source with ID '{source_id}' not found")
    
    def delete_source(self, source_id: str) -> None:
        """Delete a source from configuration."""
        config = self.get_config()
        config.sources = [s for s in config.sources if s.id != source_id]
        self.save(config)
    
    def start_watching(self) -> None:
        """Start watching config file for changes."""
        if self._observer is not None:
            return
        
        event_handler = ConfigFileHandler(self)
        self._observer = Observer()
        self._observer.schedule(event_handler, str(self.config_path.parent), recursive=False)
        self._observer.start()
        logger.info(f"Started watching config file: {self.config_path}")
    
    def stop_watching(self) -> None:
        """Stop watching config file for changes."""
        if self._observer is not None:
            self._observer.stop()
            self._observer.join()
            self._observer = None
            logger.info("Stopped watching config file")

