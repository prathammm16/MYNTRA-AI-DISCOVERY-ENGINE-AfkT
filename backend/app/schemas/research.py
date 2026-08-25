from typing import Optional, List, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field, ConfigDict


class ResearchCandidateDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    candidate_id: str
    rank: int
    title: str
    status: str = "RESEARCH CANDIDATE — NOT VALIDATED"
    linked_theme_key: str
    linked_theme_title: str
    observed_behaviour: str
    identified_barrier: str
    why_affects_wishlist_conversion: str
    evidence_count: int
    source_distribution: Dict[str, int]
    contradictory_evidence: str
    key_limitations: str
    unanswered_questions: List[str]


class SegmentHypothesisDTO(BaseModel):
    candidate_id: str
    candidate_name: str
    segment_hypothesis: str
    status: str = "Hypothesis — requires validation through primary research"
    observable_context: str
    specific_barrier: str
    shopping_situation: str


class ScreenerCriteriaDTO(BaseModel):
    inclusion_criteria: List[str]
    exclusion_criteria: List[str]
    screening_questions: List[Dict[str, Any]]
    candidate_fit_mapping: Dict[str, str]


class InterviewQuestionSectionDTO(BaseModel):
    section_code: str
    section_title: str
    purpose: str
    questions: List[str]


class InterviewGuideDTO(BaseModel):
    core_sections: List[InterviewQuestionSectionDTO]
    candidate_specific_probes: Dict[str, List[str]]


class ParticipantCaptureDTO(BaseModel):
    participant_id: str
    interview_date: Optional[date] = None
    consent_status: bool = False
    screener_responses: Dict[str, Any] = Field(default_factory=dict)
    selected_candidate_fit: str = "Awaiting Real Interview Data"
    shopping_context: str = "Awaiting Real Interview Data"
    recent_wishlist_example: str = "Awaiting Real Interview Data"
    original_reason_for_saving: str = "Awaiting Real Interview Data"
    purchase_outcome: str = "Awaiting Real Interview Data"
    barriers_encountered: str = "Awaiting Real Interview Data"
    uncertainties: str = "Awaiting Real Interview Data"
    comparison_behaviour: str = "Awaiting Real Interview Data"
    external_research: str = "Awaiting Real Interview Data"
    workarounds: str = "Awaiting Real Interview Data"
    behavioural_observations: str = "Awaiting Real Interview Data"
    direct_quotes: List[str] = Field(default_factory=list)
    interviewer_notes: str = "Awaiting Real Interview Data"


class ResearchSynthesisFrameworkDTO(BaseModel):
    candidate_id: str
    candidate_name: str
    discovery_finding: str
    ai_interpretation: str
    hypothesis_to_test: str
    unknown_to_validate: str
    validation_status: str = "Awaiting Real Interview Data"  # 'Supported', 'Partially Supported', 'Contradicted', 'Insufficient Evidence'
    interview_evidence_summary: str = "Awaiting Real Interview Data"
