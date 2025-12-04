"""FastAPI application main module."""

import logging
import os
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

from .routes import health, sources, sync, status as status_routes
from . import templates

# Configure structured logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, log_level, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - [%(request_id)s] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Add request ID filter
class RequestIDFilter(logging.Filter):
    def filter(self, record):
        record.request_id = getattr(record, 'request_id', 'N/A')
        return True

logging.getLogger().addFilter(RequestIDFilter())
logger = logging.getLogger(__name__)

# Module-level variables for graceful shutdown
_sync_engine_instance = None
_scheduler_instance = None
_config_store_instance = None


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to add request ID to all requests."""
    
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id
        
        # Add request ID to logger context
        old_factory = logging.getLogRecordFactory()
        def record_factory(*args, **kwargs):
            record = old_factory(*args, **kwargs)
            record.request_id = request_id
            return record
        logging.setLogRecordFactory(record_factory)
        
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            logging.setLogRecordFactory(old_factory)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Skylight Calendar Proxy...")
    
    # Validate environment variables
    try:
        from .dependencies import (
            get_google_service_account_file,
            get_target_calendar_id,
            get_default_timezone
        )
        get_google_service_account_file()
        get_target_calendar_id()
        get_default_timezone()
        logger.info("Environment variables validated")
    except Exception as e:
        logger.error(f"Environment variable validation failed: {e}")
        logger.error("Please check .env file configuration")
        # Continue anyway - might be running in different mode
    
    # Initialize sync engine
    try:
        from pathlib import Path
        from ..services.config_store import ConfigStore
        from ..services.google_calendar_provider import GoogleCalendarProvider
        from ..services.ics_provider import ICSProvider
        from ..services.event_normalizer import EventNormalizer
        from ..services.target_publisher import TargetPublisher
        from ..services.sync_engine import SyncEngine
        from .dependencies import (
            get_google_service_account_file,
            get_target_calendar_id,
            get_default_timezone
        )
        
        config_path = Path("config.yaml")
        if config_path.exists():
            global _config_store_instance
            _config_store_instance = ConfigStore(config_path)
            _config_store_instance.start_watching()  # Start file watching
            config_store = _config_store_instance
            
            service_account_file = get_google_service_account_file()
            target_calendar_id = get_target_calendar_id()
            default_timezone = get_default_timezone()
            
            google_provider = GoogleCalendarProvider(str(service_account_file))
            ics_provider = ICSProvider()
            normalizer = EventNormalizer(default_timezone)
            publisher = TargetPublisher(str(service_account_file), target_calendar_id)
            
            sync_engine = SyncEngine(
                config_store,
                google_provider,
                ics_provider,
                normalizer,
                publisher
            )
            
            # Set sync engine in routes
            sync.set_sync_engine(sync_engine)
            status_routes.set_sync_engine(sync_engine)
            
            # Store sync engine globally for shutdown
            global _sync_engine_instance
            _sync_engine_instance = sync_engine
            
            # Start sync scheduler if enabled
            if config.sync_interval_seconds > 0:
                from ..services.sync_scheduler import SyncScheduler
                global _scheduler_instance
                _scheduler_instance = SyncScheduler(sync_engine, config.sync_interval_seconds)
                _scheduler_instance.start()
                logger.info(f"Sync scheduler started with {config.sync_interval_seconds}s interval")
            
            logger.info("Sync engine initialized")
        else:
            logger.warning("Config file not found, sync engine not initialized")
    except Exception as e:
        logger.error(f"Failed to initialize sync engine: {e}", exc_info=True)
    
    yield
    
    # Shutdown
    logger.info("Shutting down Skylight Calendar Proxy...")
    
    # Graceful shutdown: wait for in-progress syncs
    global _sync_engine_instance, _scheduler_instance
    try:
        if _sync_engine_instance:
            status = _sync_engine_instance.get_status()
            if status.sync_in_progress:
                logger.info("Waiting for in-progress sync to complete...")
                # Wait up to 60 seconds for sync to complete
                import asyncio
                for _ in range(60):
                    await asyncio.sleep(1)
                    status = _sync_engine_instance.get_status()
                    if not status.sync_in_progress:
                        break
                if status.sync_in_progress:
                    logger.warning("Sync still in progress after 60 seconds, shutting down anyway")
    except Exception as e:
        logger.error(f"Error during graceful shutdown: {e}", exc_info=True)
    
    # Stop scheduler
    try:
        if _scheduler_instance:
            _scheduler_instance.stop()
            _scheduler_instance = None
    except Exception as e:
        logger.error(f"Error stopping scheduler: {e}", exc_info=True)
    
    # Stop file watching
    global _config_store_instance
    try:
        if _config_store_instance:
            _config_store_instance.stop_watching()
            _config_store_instance = None
    except Exception as e:
        logger.error(f"Error stopping file watcher: {e}", exc_info=True)


# Create FastAPI app
app = FastAPI(
    title="Skylight Calendar Proxy",
    description="Self-hosted calendar proxy service for aggregating and syncing calendar events",
    version="1.0.0",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(RequestIDMiddleware)

# Mount static files
app.mount("/static", StaticFiles(directory="src/ui/static"), name="static")

# CORS configuration (for future frontend separation)
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:8000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Error handling middleware
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Check if request wants HTML
    if "text/html" in request.headers.get("accept", ""):
        from . import templates
        return templates.TemplateResponse(
            "500.html",
            {
                "request": request,
                "error_detail": str(exc) if logger.level <= logging.DEBUG else None
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": str(exc) if logger.level <= logging.DEBUG else None
        }
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": "Validation error", "detail": str(exc)}
    )


@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(request: Request, exc: FileNotFoundError):
    """Handle file not found errors."""
    logger.warning(f"File not found: {exc}")
    
    # Check if request wants HTML
    if "text/html" in request.headers.get("accept", ""):
        from . import templates
        return templates.TemplateResponse(
            "404.html",
            {"request": request},
            status_code=status.HTTP_404_NOT_FOUND
        )
    
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"error": "File not found", "detail": str(exc)}
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with proper error pages."""
    if exc.status_code == 404:
        if "text/html" in request.headers.get("accept", ""):
            from . import templates
            return templates.TemplateResponse(
                "404.html",
                {"request": request},
                status_code=404
            )
    
    # For other HTTP exceptions, use default FastAPI handler
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(sources.router, prefix="/api/sources", tags=["Sources"])
app.include_router(sources.ui_router, prefix="/sources", tags=["UI"])
app.include_router(sync.router, prefix="/api/sync", tags=["Sync"])
app.include_router(status_routes.router, prefix="/api", tags=["Status"])
app.include_router(status_routes.ui_router, tags=["UI"])


@app.get("/")
async def root():
    """Root endpoint redirects to dashboard."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/dashboard")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

