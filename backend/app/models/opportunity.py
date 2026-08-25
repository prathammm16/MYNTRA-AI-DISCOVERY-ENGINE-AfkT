from typing import Optional, List, Dict, Any, TYPE_CHECKING
from sqlalchemy import String, Integer, Float, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid

if TYPE_CHECKING:
    from app.models.dataset import Dataset
    from app.models.theme import Theme


class Opportunity(Base, TimestampMixin):
    """Problem exploration space prioritized for primary user research."""
    __tablename__ = "opportunities"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    dataset_id: Mapped[str] = mapped_column(String(36), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False)
    theme_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("themes.id", ondelete="SET NULL"), nullable=True)
    
    rank: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    observed_behaviour: Mapped[str] = mapped_column(Text, nullable=False)
    identified_barrier: Mapped[str] = mapped_column(Text, nullable=False)
    unmet_need: Mapped[str] = mapped_column(Text, nullable=False)
    opportunity_description: Mapped[str] = mapped_column(Text, nullable=False)
    target_segment: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Metric Tree Connection
    affected_product_outcome: Mapped[str] = mapped_column(String(255), nullable=False)
    metric_connection_type: Mapped[str] = mapped_column(
        String(50), default="MODERATE_INDIRECT", nullable=False
    )  # 'DIRECT', 'STRONG_INDIRECT', 'MODERATE_INDIRECT', 'WEAK'
    potential_metric_influence_rationale: Mapped[str] = mapped_column(Text, nullable=False)
    
    confidence_level: Mapped[str] = mapped_column(String(50), default="MEDIUM", nullable=False)
    known_evidence_summary: Mapped[str] = mapped_column(Text, nullable=False)
    critical_unknowns: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)

    # Relationships
    dataset: Mapped["Dataset"] = relationship("Dataset", back_populates="opportunities")
    theme: Mapped[Optional["Theme"]] = relationship("Theme", back_populates="opportunities")
    score: Mapped[Optional["OpportunityScore"]] = relationship(
        "OpportunityScore", back_populates="opportunity", uselist=False, cascade="all, delete-orphan"
    )
    research_handoff: Mapped[Optional["ResearchHandoff"]] = relationship(
        "ResearchHandoff", back_populates="opportunity", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_opps_dataset", "dataset_id"),
        Index("idx_opps_rank", "rank"),
    )

    def __repr__(self) -> str:
        return f"<Opportunity(id={self.id}, rank={self.rank}, title='{self.title[:30]}...')>"


class OpportunityScore(Base, TimestampMixin):
    """Deterministic score components separating data-derived signals from PM hypothesis assumptions."""
    __tablename__ = "opportunity_scores"

    opportunity_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("opportunities.id", ondelete="CASCADE"), primary_key=True
    )
    
    # Data-Derived Components (70% Weight)
    evidence_strength_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)  # 25%
    metric_proximity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)   # 25%
    frequency_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)          # 20%
    
    # PM Hypothesis / Assessment Components (30% Weight)
    user_impact_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)        # 15%
    feasibility_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)        # 15%
    
    # Final Deterministic Total (0-100)
    final_opportunity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    score_calculation_explanation: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Relationships
    opportunity: Mapped["Opportunity"] = relationship("Opportunity", back_populates="score")

    def __repr__(self) -> str:
        return f"<OpportunityScore(opp_id={self.opportunity_id}, final={self.final_opportunity_score})>"


class ResearchHandoff(Base, TimestampMixin):
    """Structured handoff specification to prepare for 5-6 primary user interviews."""
    __tablename__ = "research_handoffs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    opportunity_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("opportunities.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    
    target_interview_segment: Mapped[str] = mapped_column(String(255), nullable=False)
    what_public_evidence_suggests: Mapped[str] = mapped_column(Text, nullable=False)
    what_remains_unknown: Mapped[str] = mapped_column(Text, nullable=False)
    behavioral_hypotheses_to_validate: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    suggested_interview_questions: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    disconfirming_probes: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    falsification_criteria: Mapped[str] = mapped_column(Text, nullable=False)

    # Relationships
    opportunity: Mapped["Opportunity"] = relationship("Opportunity", back_populates="research_handoff")

    def __repr__(self) -> str:
        return f"<ResearchHandoff(id={self.id}, opp_id={self.opportunity_id})>"
