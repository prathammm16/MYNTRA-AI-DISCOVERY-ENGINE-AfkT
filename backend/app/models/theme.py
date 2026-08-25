from typing import Optional, List, TYPE_CHECKING
from sqlalchemy import String, Integer, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid

if TYPE_CHECKING:
    from app.models.dataset import Dataset
    from app.models.behavior import AnalyzedEvidence
    from app.models.opportunity import Opportunity


class Theme(Base, TimestampMixin):
    """Semantic cluster grouping recurring behavioral friction points and uncertainties."""
    __tablename__ = "themes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    dataset_id: Mapped[str] = mapped_column(String(36), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    theme_key: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., 'THEME_SIZE_CONSISTENCY_GAP'
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    primary_barrier_category: Mapped[str] = mapped_column(String(100), nullable=False)
    evidence_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    source_diversity_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    confidence_level: Mapped[str] = mapped_column(String(50), default="MEDIUM", nullable=False)  # 'HIGH', 'MEDIUM', 'LOW', 'INSUFFICIENT'
    limitations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="themes")
    evidence_mappings: Mapped[List["ThemeEvidenceMap"]] = relationship(
        "ThemeEvidenceMap", back_populates="theme", cascade="all, delete-orphan"
    )
    opportunities: Mapped[List["Opportunity"]] = relationship(
        "Opportunity", back_populates="theme", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_themes_dataset", "dataset_id"),
        Index("idx_themes_key", "theme_key"),
    )

    def __repr__(self) -> str:
        return f"<Theme(id={self.id}, title='{self.title}', count={self.evidence_count})>"


class ThemeEvidenceMap(Base):
    """Many-to-many junction table mapping themes to individual analyzed evidence items."""
    __tablename__ = "theme_evidence_map"

    theme_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("themes.id", ondelete="CASCADE"), primary_key=True
    )
    analyzed_evidence_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("analyzed_evidence.id", ondelete="CASCADE"), primary_key=True
    )

    # Relationships
    theme: Mapped["Theme"] = relationship("Theme", back_populates="evidence_mappings")
    analyzed_evidence: Mapped["AnalyzedEvidence"] = relationship("AnalyzedEvidence", back_populates="theme_mappings")

    def __repr__(self) -> str:
        return f"<ThemeEvidenceMap(theme_id={self.theme_id}, evidence_id={self.analyzed_evidence_id})>"
