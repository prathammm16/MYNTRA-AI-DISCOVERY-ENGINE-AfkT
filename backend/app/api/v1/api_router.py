from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    datasets,
    analysis,
    evidence,
    themes,
    opportunities,
    discovery,
    research,
    survey,
    copilot
)

api_router = APIRouter()

# Register V1 Endpoints
api_router.include_router(health.router)
api_router.include_router(datasets.router)
api_router.include_router(analysis.router)
api_router.include_router(evidence.router)
api_router.include_router(themes.router)
api_router.include_router(opportunities.router)
api_router.include_router(discovery.router)
api_router.include_router(research.router)
api_router.include_router(survey.router)
api_router.include_router(copilot.router)
