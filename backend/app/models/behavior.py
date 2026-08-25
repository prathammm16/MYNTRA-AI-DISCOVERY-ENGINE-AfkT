from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, Float, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid

if TYPE_CHECKING:
    from app.models.dataset import Dataset
    from app.models.evidence import NormalizedEvidence
    from app.models.theme import Theme, ThemeEvidenceMap


class AnalyzedEvidence(Base, TimestampMixin):
    """Structured multi-field behavioral analysis derived from normalized evidence."""
    __tablename__ = "analyzed_evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    normalized_evidence_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("normalized_evidence.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    dataset_id: Mapped[str] = mapped_column(String(36), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    
    # Behavioral Extraction Fields
    user_context: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # e.g., 'Occasion-driven shopper'
    shopping_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # e.g., 'Ethnic Wear'
    wishlist_intent: Mapped[str] = mapped_column(
        String(100), default="UNKNOWN_OR_UNCLEAR", nullable=False
    )  # 'ACTIVE_PURCHASE_INTENT', 'SHORTLISTING_COMPARISON', 'BOOKMARKING_INSPIRATION', 'UNKNOWN_OR_UNCLEAR'
    
    desired_outcome: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    primary_barrier: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    barrier_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # 'FIT_SIZE_UNCERTAINTY', 'QUALITY_MATERIAL_DOUBT', etc.
    root_cause: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    remaining_uncertainty: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    external_workaround: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # 'YOUTUBE_TRY_ON', 'REDDIT_THREAD', etc.
    journey_stage: Mapped[str] = mapped_column(
        String(100), default="UNKNOWN", nullable=False
    )  # 'DISCOVERY', 'CONSIDERATION', 'WISHLIST_ADD', 'POST_WISHLIST_EVALUATION', 'COMPARISON', 'DECISION', 'CART', 'CHECKOUT', 'POSTPONEMENT', 'ABANDONMENT'
    
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    evidence_limitations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    normalized_evidence: Mapped["NormalizedEvidence"] = relationship("NormalizedEvidence", back_populates="analyzed_evidence")
    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="analyzed_evidences")
    theme_mappings: Mapped[List["ThemeEvidenceMap"]] = relationship(
        "ThemeEvidenceMap", back_populates="analyzed_evidence", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_analyzed_dataset", "dataset_id"),
        Index("idx_analyzed_intent", "wishlist_intent"),
        Index("idx_analyzed_barrier_cat", "barrier_category"),
        Index("idx_analyzed_journey", "journey_stage"),
    )

    def __repr__(self) -> str:
        return f"<AnalyzedEvidence(id={self.id}, intent='{self.wishlist_intent}', barrier='{self.barrier_category}')>"
