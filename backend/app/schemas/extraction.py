from typing import Optional, List
from pydantic import BaseModel, Field


class RelevanceClassificationItem(BaseModel):
    record_index: int = Field(..., description="Index of the record in the batch")
    relevance_label: str = Field(
        ...,
        description="Must be one of: 'RELEVANT', 'PARTIALLY_RELEVANT', 'IRRELEVANT', 'UNCLEAR'"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0.0 and 1.0")
    reasoning: str = Field(..., description="Brief empirical reasoning for relevance classification")


class RelevanceBatchOutput(BaseModel):
    items: List[RelevanceClassificationItem]


class BehavioralExtractionItem(BaseModel):
    record_index: int = Field(..., description="Index of the record in the batch")
    user_context: str = Field(
        default="Not Mentioned",
        description="Identified user persona, occasion, or shopping context, or 'Not Mentioned'"
    )
    shopping_category: str = Field(
        default="General",
        description="Product category (e.g., 'Ethnic Wear', 'Western Wear', 'Footwear', 'Workwear', or 'General')"
    )
    wishlist_intent: str = Field(
        ...,
        description="Must be one of: 'ACTIVE_PURCHASE_INTENT', 'SHORTLISTING_COMPARISON', 'BOOKMARKING_INSPIRATION', 'UNKNOWN_OR_UNCLEAR'"
    )
    desired_outcome: str = Field(
        default="Not Mentioned",
        description="What the user was trying to accomplish before hesitating"
    )
    primary_barrier: str = Field(
        default="None Detected",
        description="Specific friction or obstacle preventing purchase, or 'None Detected'"
    )
    barrier_category: str = Field(
        default="None Detected",
        description="Must be one of: 'FIT_SIZE_UNCERTAINTY', 'QUALITY_MATERIAL_DOUBT', 'PRICE_VALUE_HESITATION', 'SOCIAL_PROOF_TRUST', 'WORKAROUND_SEARCH', 'None Detected'"
    )
    root_cause: str = Field(
        default="Not Mentioned",
        description="Underlying reason why the barrier exists in user feedback, or 'Not Mentioned'"
    )
    remaining_uncertainty: str = Field(
        default="Not Mentioned",
        description="Specific unanswered question the shopper has, or 'Not Mentioned'"
    )
    external_workaround: str = Field(
        default="None Detected",
        description="External action taken (e.g. YouTube try-on, Reddit thread, ordering multiple sizes, offline visit), or 'None Detected'"
    )
    journey_stage: str = Field(
        ...,
        description="Must be one of: 'DISCOVERY', 'CONSIDERATION', 'WISHLIST_ADD', 'POST_WISHLIST_EVALUATION', 'COMPARISON', 'DECISION', 'CART', 'CHECKOUT', 'POSTPONEMENT', 'ABANDONMENT', 'UNKNOWN'"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score between 0.0 and 1.0")
    evidence_limitations: str = Field(
        default="None",
        description="Any ambiguity, missing details, or data limitations in this text"
    )


class BehavioralBatchOutput(BaseModel):
    items: List[BehavioralExtractionItem]
