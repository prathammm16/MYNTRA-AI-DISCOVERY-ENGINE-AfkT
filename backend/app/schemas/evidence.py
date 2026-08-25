from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class RawEvidenceDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    dataset_id: str
    source_platform: str
    source_id: Optional[str] = None
    source_url: str
    source_date: Optional[date] = None
    collection_date: date
    raw_text: str
    rating: Optional[float] = None
    category: Optional[str] = None
    author: Optional[str] = None
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
    is_demo: bool = False
    created_at: datetime


class NormalizedEvidenceDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    raw_evidence_id: str
    dataset_id: str
    normalized_text: str
    text_hash: str
    is_duplicate: bool
    relevance_label: str
    relevance_confidence: float
    relevance_reasoning: Optional[str] = None
    language: str
    created_at: datetime


class AnalyzedEvidenceDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    normalized_evidence_id: str
    dataset_id: str
    user_context: Optional[str] = None
    shopping_category: Optional[str] = None
    wishlist_intent: str
    desired_outcome: Optional[str] = None
    primary_barrier: Optional[str] = None
    barrier_category: Optional[str] = None
    root_cause: Optional[str] = None
    remaining_uncertainty: Optional[str] = None
    external_workaround: Optional[str] = None
    journey_stage: str
    confidence: float
    evidence_limitations: Optional[str] = None
    created_at: datetime


class EvidenceTripleDTO(BaseModel):
    """Joined DTO demonstrating full traceability: Raw -> Normalized -> Analyzed."""
    evidence_id: str = Field(..., description="Unique evidence ID (maps to raw_evidence.id)")
    dataset_id: str
    raw: RawEvidenceDTO
    normalized: Optional[NormalizedEvidenceDTO] = None
    analyzed: Optional[AnalyzedEvidenceDTO] = None


class PaginatedEvidenceDTO(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[EvidenceTripleDTO]
