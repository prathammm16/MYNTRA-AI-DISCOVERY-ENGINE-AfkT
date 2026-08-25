from typing import Optional, Dict, Any, TYPE_CHECKING
from datetime import date, datetime, timezone
from sqlalchemy import String, Boolean, Integer, Float, Text, Date, DateTime, JSON, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid, utc_now

if TYPE_CHECKING:
    from app.models.dataset import Dataset
    from app.models.behavior import AnalyzedEvidence


class RawEvidence(Base):
    """Immutable source evidence record. Never modified after ingestion."""
    __tablename__ = "raw_evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    dataset_id: Mapped[str] = mapped_column(String(36), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    source_platform: Mapped[str] = mapped_column(String(100), nullable=False)  # 'play_store', 'app_store', 'reddit', 'forum'
    source_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    source_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    collection_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    author: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metadata_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    # Relationships
    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="raw_evidences")
    normalized_evidence: Mapped[Optional["NormalizedEvidence"]] = relationship(
        "NormalizedEvidence", back_populates="raw_evidence", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_raw_evidence_dataset", "dataset_id"),
        Index("idx_raw_evidence_source", "source_platform"),
    )

    def __repr__(self) -> str:
        return f"<RawEvidence(id={self.id}, source='{self.source_platform}', url='{self.source_url[:30]}...')>"


class NormalizedEvidence(Base, TimestampMixin):
    """Normalized, deduplicated, and relevance-classified evidence record."""
    __tablename__ = "normalized_evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    raw_evidence_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("raw_evidence.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    dataset_id: Mapped[str] = mapped_column(String(36), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False)
    text_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # SHA-256
    is_duplicate: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    relevance_label: Mapped[str] = mapped_column(String(50), default="UNCLEAR", nullable=False)  # 'RELEVANT', 'PARTIALLY_RELEVANT', 'IRRELEVANT', 'UNCLEAR'
    relevance_confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    relevance_reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)

    # Relationships
    raw_evidence: Mapped["RawEvidence"] = relationship("RawEvidence", back_populates="normalized_evidence")
    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="normalized_evidences")
    analyzed_evidence: Mapped[Optional["AnalyzedEvidence"]] = relationship(
        "AnalyzedEvidence", back_populates="normalized_evidence", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_norm_dataset", "dataset_id"),
        Index("idx_norm_relevance", "relevance_label"),
        Index("idx_norm_hash", "text_hash"),
    )

    def __repr__(self) -> str:
        return f"<NormalizedEvidence(id={self.id}, relevance='{self.relevance_label}', dup={self.is_duplicate})>"
