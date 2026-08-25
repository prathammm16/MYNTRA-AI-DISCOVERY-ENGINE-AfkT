from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from app.schemas.theme import ThemeDTO
from app.schemas.evidence import EvidenceTripleDTO


class OpportunityScoreDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    opportunity_id: str
    evidence_strength_score: float = Field(..., description="Evidence frequency and volume score (0-100)")
    metric_proximity_score: float = Field(..., description="Directness of link to 30-day wishlist conversion (0-100)")
    frequency_score: float = Field(..., description="Cross-source diversity score (0-100)")
    user_impact_score: float = Field(..., description="Severity of drop-off / workaround friction (0-100)")
    feasibility_score: float = Field(..., description="Clarity of affected segment context (0-100)")
    final_opportunity_score: float = Field(..., description="Deterministic weighted total score (0-100)")
    score_calculation_explanation: Dict[str, Any] = Field(default_factory=dict)


class OpportunityDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    dataset_id: str
    theme_id: Optional[str] = None
    rank: Optional[int] = None
    title: str
    observed_behaviour: str
    identified_barrier: str
    unmet_need: str
    opportunity_description: str
    target_segment: str
    affected_product_outcome: str
    metric_connection_type: str
    potential_metric_influence_rationale: str
    confidence_level: str
    known_evidence_summary: str
    critical_unknowns: List[str] = Field(default_factory=list)
    score: Optional[OpportunityScoreDTO] = None
    created_at: datetime


class OpportunityDetailDTO(OpportunityDTO):
    theme: Optional[ThemeDTO] = None
    supporting_evidence: List[EvidenceTripleDTO] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    contradictory_evidence_notes: Optional[str] = None
    risks_and_limitations: Optional[str] = None
