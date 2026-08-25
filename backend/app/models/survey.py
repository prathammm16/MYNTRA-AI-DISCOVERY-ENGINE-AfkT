from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import String, Text, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid


class RawSurveyResponse(Base, TimestampMixin):
    """Immutable raw submission record from Google Forms export (CSV or Excel)."""
    __tablename__ = "raw_survey_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    submission_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    raw_data_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    row_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    source_filename: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    normalized_response: Mapped[Optional["NormalizedSurveyResponse"]] = relationship(
        "NormalizedSurveyResponse", back_populates="raw_survey", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<RawSurveyResponse(id={self.id}, hash={self.row_hash[:8]})>"


class NormalizedSurveyResponse(Base, TimestampMixin):
    """Cleaned, validated, and categorized primary research survey response."""
    __tablename__ = "normalized_survey_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    raw_survey_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("raw_survey_responses.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    respondent_id: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    submission_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    # Eligibility & Profile
    is_eligible: Mapped[bool] = mapped_column(Boolean, default=True, index=True, nullable=False)
    ineligibility_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    shopping_frequency: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    wishlist_item_count: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    recency_of_activity: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Wishlist Experience & Outcomes
    recent_item_outcome: Mapped[Optional[str]] = mapped_column(String(100), index=True, nullable=True)
    product_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Multi-Select Behavioural Signals
    reasons_for_saving: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    hesitation_reasons: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    missing_information: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    external_sources_used: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    actions_workarounds: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    
    # Qualitative & Follow-up
    unfiltered_comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    interview_willingness: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    contact_info: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Integrity Flags
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)

    # Relationships
    raw_survey: Mapped["RawSurveyResponse"] = relationship("RawSurveyResponse", back_populates="normalized_response")

    def __repr__(self) -> str:
        return f"<NormalizedSurveyResponse(id={self.id}, respondent={self.respondent_id}, eligible={self.is_eligible})>"
