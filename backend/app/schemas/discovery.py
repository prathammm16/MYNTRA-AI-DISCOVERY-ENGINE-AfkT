from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.schemas.theme import ThemeDTO
from app.schemas.opportunity import OpportunityDTO


class DiscoveryRunResponseDTO(BaseModel):
    dataset_id: str
    themes_count: int
    opportunities_count: int
    status: str
    message: str


class DiscoverySummaryDTO(BaseModel):
    dataset_id: str
    total_records_analyzed: int
    source_distribution: Dict[str, int]
    themes: List[ThemeDTO]
    ranked_opportunities: List[OpportunityDTO]
    methodology_summary: Dict[str, Any]
