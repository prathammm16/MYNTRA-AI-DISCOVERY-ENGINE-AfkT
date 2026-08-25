from datetime import datetime, timezone
from fastapi import APIRouter, status
from app.core.config import settings
from app.core.database import check_db_connectivity
from app.schemas.health import HealthResponse, DatabaseStatus

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="System Health Check",
    description="Check backend system and database connectivity status."
)
async def get_health_status() -> HealthResponse:
    db_info = await check_db_connectivity()
    db_status = DatabaseStatus(
        connected=db_info["connected"],
        database_dialect=db_info["database_dialect"],
        error=db_info["error"]
    )
    
    overall_status = "ok" if db_status.connected else "degraded"
    
    return HealthResponse(
        status=overall_status,
        app_name="Myntra Pulse — AI-Powered Wishlist Discovery Engine",
        version="1.0.0",
        environment=settings.ENVIRONMENT,
        timestamp=datetime.now(timezone.utc),
        database=db_status
    )
