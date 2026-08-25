from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.evidence import EvidenceTripleDTO


class ThemeDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    dataset_id: str
    theme_key: str
    title: str
    description: str
    primary_barrier_category: str
    evidence_count: int
    source_diversity_count: int
    confidence_level: str
    limitations: Optional[str] = None
    created_at: datetime


class ThemeDetailDTO(ThemeDTO):
    source_distribution: Dict[str, int] = Field(default_factory=dict)
    behaviour_patterns: List[str] = Field(default_factory=list)
    possible_root_causes: List[str] = Field(default_factory=list)
    affected_contexts: List[str] = Field(default_factory=list)
    supporting_evidence: List[EvidenceTripleDTO] = Field(default_factory=list)
    contradictory_evidence_notes: Optional[str] = None
