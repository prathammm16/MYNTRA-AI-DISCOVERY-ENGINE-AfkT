from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class SurveyUploadResponseDTO(BaseModel):
    total_raw_rows: int
    new_responses_ingested: int
    duplicates_detected: int
    eligible_count: int
    ineligible_count: int
    status: str
    message: str


class SurveyResponseItemDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    respondent_id: str
    submission_timestamp: Optional[datetime] = None
    is_eligible: bool
    ineligibility_reason: Optional[str] = None
    shopping_frequency: Optional[str] = None
    wishlist_item_count: Optional[str] = None
    recency_of_activity: Optional[str] = None
    recent_item_outcome: Optional[str] = None
    product_category: Optional[str] = None
    reasons_for_saving: List[str] = Field(default_factory=list)
    hesitation_reasons: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    external_sources_used: List[str] = Field(default_factory=list)
    actions_workarounds: List[str] = Field(default_factory=list)
    unfiltered_comments: Optional[str] = None
    interview_willingness: bool = False
    contact_info: Optional[str] = None
    is_duplicate: bool = False


class SurveySummaryAnalysisDTO(BaseModel):
    status: str = "Awaiting Real Google Form Survey Data"
    total_responses_received: int = 0
    eligible_responses_count: int = 0
    ineligible_responses_count: int = 0
    duplicate_submissions_count: int = 0
    outcome_distribution: Dict[str, int] = Field(default_factory=dict)
    reasons_for_saving_ranking: List[Dict[str, Any]] = Field(default_factory=list)
    top_hesitation_barriers_ranking: List[Dict[str, Any]] = Field(default_factory=list)
    missing_information_ranking: List[Dict[str, Any]] = Field(default_factory=list)
    external_research_sources_ranking: List[Dict[str, Any]] = Field(default_factory=list)
    workarounds_ranking: List[Dict[str, Any]] = Field(default_factory=list)
    category_distribution: Dict[str, int] = Field(default_factory=dict)
    interview_willing_count: int = 0


class SurveySynthesisComparisonItemDTO(BaseModel):
    theme_key: str
    theme_title: str
    phase3_discovery_signal: str
    phase3_evidence_count: int
    survey_finding_summary: str
    survey_support_count: int
    synthesis_classification: str = "Awaiting Real Survey Data"  # 'Supported', 'Partially Supported', 'Contradicted', 'New Finding', 'Insufficient Evidence'
    pm_takeaway: str = "Awaiting Real Survey Data"


class SurveySynthesisComparisonDTO(BaseModel):
    status: str
    comparison_items: List[SurveySynthesisComparisonItemDTO]
