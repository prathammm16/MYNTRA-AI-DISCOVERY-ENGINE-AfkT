from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class DatabaseStatus(BaseModel):
    connected: bool = Field(..., description="Database connection health")
    database_dialect: str = Field(..., description="SQLAlchemy dialect name (e.g. postgresql, sqlite)")
    error: Optional[str] = Field(None, description="Error message if connection failed")


class HealthResponse(BaseModel):
    status: str = Field(..., description="Overall system health status (ok, degraded, error)")
    app_name: str = Field(default="Myntra Pulse", description="Application Name")
    version: str = Field(default="1.0.0", description="Application Version")
    environment: str = Field(..., description="Active environment (development, test, production)")
    timestamp: datetime = Field(..., description="Current UTC timestamp")
    database: DatabaseStatus = Field(..., description="Database status details")
