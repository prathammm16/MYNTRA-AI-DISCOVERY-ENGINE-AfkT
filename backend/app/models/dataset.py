from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import String, Boolean, Integer, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid

if TYPE_CHECKING:
    from app.models.evidence import RawEvidence, NormalizedEvidence
    from app.models.behavior import AnalyzedEvidence
    from app.models.theme import Theme
    from app.models.opportunity import Opportunity


class Dataset(Base, TimestampMixin):
    """Represents an ingested batch of research data (preloaded or user-uploaded CSV)."""
    __tablename__ = "datasets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_types: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)  # ['play_store', 'reddit', 'app_store']
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    total_records: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_records: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    relevant_records: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="PENDING", nullable=False)  # 'PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    raw_evidences: Mapped[List["RawEvidence"]] = relationship(
        "RawEvidence", back_populates="dataset", cascade="all, delete-orphan"
    )
    normalized_evidences: Mapped[List["NormalizedEvidence"]] = relationship(
        "NormalizedEvidence", back_populates="dataset", cascade="all, delete-orphan"
    )
    analyzed_evidences: Mapped[List["AnalyzedEvidence"]] = relationship(
        "AnalyzedEvidence", back_populates="dataset", cascade="all, delete-orphan"
    )
    themes: Mapped[List["Theme"]] = relationship(
        "Theme", back_populates="dataset", cascade="all, delete-orphan"
    )
    opportunities: Mapped[List["Opportunity"]] = relationship(
        "Opportunity", back_populates="dataset", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Dataset(id={self.id}, name='{self.name}', status='{self.status}')>"
