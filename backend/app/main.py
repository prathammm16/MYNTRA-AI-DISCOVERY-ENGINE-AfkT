from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.core.database import init_db, check_db_connectivity
from app.core.exceptions import (
    AppException,
    app_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from app.api.v1.api_router import api_router
from app.schemas.health import HealthResponse, DatabaseStatus
from datetime import datetime, timezone

# Initialize structured logging
setup_logging(settings.LOG_LEVEL)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan event handler for startup and shutdown routines."""
    logger.info(f"Starting Myntra Pulse Backend [{settings.ENVIRONMENT}]...")
    
    # Initialize database tables
    try:
        await init_db()
        logger.info("Database initialized successfully.")
    except Exception as e:
        logger.error(f"Database initialization error on startup: {e}")
        
    yield
    
    logger.info("Shutting down Myntra Pulse Backend...")


# Instantiate FastAPI application
app = FastAPI(
    title="Myntra Pulse — AI-Powered Wishlist Discovery Engine API",
    description=(
        "Production REST API for Myntra Pulse, turning public fashion-shopping "
        "evidence into prioritized growth opportunities for 30-Day Wishlist-to-Purchase Conversion."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Configure CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Exception Handlers
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Top-level Root /health endpoint
@app.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    tags=["Health"],
    summary="Root Health Check"
)
async def root_health_check() -> HealthResponse:
    db_info = await check_db_connectivity()
    db_status = DatabaseStatus(
        connected=db_info["connected"],
        database_dialect=db_info["database_dialect"],
        error=db_info["error"]
    )
    
    return HealthResponse(
        status="ok" if db_status.connected else "degraded",
        app_name="Myntra Pulse — AI-Powered Wishlist Discovery Engine",
        version="1.0.0",
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc),
        database=db_status
    )


# Include API V1 Router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)
