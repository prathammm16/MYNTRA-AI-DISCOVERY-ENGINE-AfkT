import pytest
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import (
    Dataset,
    RawEvidence,
    NormalizedEvidence,
    AnalyzedEvidence,
    Theme,
    ThemeEvidenceMap,
    Opportunity,
    OpportunityScore,
    ResearchHandoff
)


@pytest.mark.asyncio
async def test_relational_schema_and_foreign_keys(db_session: AsyncSession):
    """Verify that all Phase 1 database models insert and link cleanly via foreign keys."""
    # 1. Insert Dataset
    dataset = Dataset(
        name="Test Ingestion Batch",
        source_types=["play_store", "reddit"],
        description="Phase 1 verification batch",
        is_demo=False
    )
    db_session.add(dataset)
    await db_session.flush()
    assert dataset.id is not None

    # 2. Insert RawEvidence (Immutable source)
    raw = RawEvidence(
        dataset_id=dataset.id,
        source_platform="reddit",
        source_url="https://reddit.com/r/IndianFashionAddicts/comments/test",
        source_date=date(2024, 2, 14),
        raw_text="Saved three kurtas but could not decide which size Medium to buy.",
        category="Ethnic Wear"
    )
    db_session.add(raw)
    await db_session.flush()
    assert raw.id is not None

    # 3. Insert NormalizedEvidence
    norm = NormalizedEvidence(
        raw_evidence_id=raw.id,
        dataset_id=dataset.id,
        normalized_text="saved three kurtas but could not decide which size medium to buy",
        text_hash="dummyhash12345",
        is_duplicate=False,
        relevance_label="RELEVANT",
        relevance_confidence=0.95
    )
    db_session.add(norm)
    await db_session.flush()
    assert norm.id is not None

    # 4. Insert AnalyzedEvidence
    analyzed = AnalyzedEvidence(
        normalized_evidence_id=norm.id,
        dataset_id=dataset.id,
        user_context="Festive shopper",
        shopping_category="Ethnic Wear",
        wishlist_intent="SHORTLISTING_COMPARISON",
        primary_barrier="Cross-brand size ambiguity",
        barrier_category="FIT_SIZE_UNCERTAINTY",
        journey_stage="POST_WISHLIST_EVALUATION",
        confidence=0.90
    )
    db_session.add(analyzed)
    await db_session.flush()
    assert analyzed.id is not None

    # 5. Insert Theme & Map to Evidence
    theme = Theme(
        dataset_id=dataset.id,
        theme_key="THEME_SIZE_CONSISTENCY_GAP",
        title="Cross-Brand Size Consistency Gap",
        description="Users save items across multiple brands but experience sizing uncertainty.",
        primary_barrier_category="FIT_SIZE_UNCERTAINTY",
        evidence_count=1,
        source_diversity_count=1
    )
    db_session.add(theme)
    await db_session.flush()

    theme_map = ThemeEvidenceMap(
        theme_id=theme.id,
        analyzed_evidence_id=analyzed.id
    )
    db_session.add(theme_map)
    await db_session.flush()

    # 6. Insert Opportunity & Score
    opp = Opportunity(
        dataset_id=dataset.id,
        theme_id=theme.id,
        rank=1,
        title="Cross-Brand Sizing Calibration Guidance",
        observed_behaviour="Users shortlist 2-4 items across different brands before purchase.",
        identified_barrier="Uncertainty regarding brand-specific sizing variations.",
        unmet_need="Need standard calibration across brand sizing charts.",
        opportunity_description="Provide standardized size comparison during wishlist consideration.",
        target_segment="Cross-brand shoppers",
        affected_product_outcome="Shortlist Evaluation Efficiency",
        metric_connection_type="DIRECT",
        potential_metric_influence_rationale="Resolving sizing doubts post-wishlist directly triggers checkout.",
        confidence_level="HIGH",
        known_evidence_summary="Strong recurring signal across Reddit threads."
    )
    db_session.add(opp)
    await db_session.flush()

    score = OpportunityScore(
        opportunity_id=opp.id,
        evidence_strength_score=85.0,
        metric_proximity_score=95.0,
        frequency_score=70.0,
        user_impact_score=80.0,
        feasibility_score=90.0,
        final_opportunity_score=83.5,
        score_calculation_explanation={"formula": "0.25*ES + 0.25*MP + 0.20*FR + 0.15*UI + 0.15*FE"}
    )
    db_session.add(score)

    # 7. Insert ResearchHandoff
    handoff = ResearchHandoff(
        opportunity_id=opp.id,
        target_interview_segment="Users with 3+ items wishlisted from distinct brands",
        what_public_evidence_suggests="Users hesitate to purchase due to differing size charts.",
        what_remains_unknown="Whether users would trust automated sizing cross-references.",
        behavioral_hypotheses_to_validate=["Users abandon wishlists when brand sizing is uncertain."],
        suggested_interview_questions=["How do you choose your size when buying from a new brand on Myntra?"],
        disconfirming_probes=["Do you routinely order multiple sizes and return one?"],
        falsification_criteria="If users report that sizing was never a reason for delaying a wishlisted order."
    )
    db_session.add(handoff)
    await db_session.commit()

    # Query back with explicit async eager loading
    stmt = (
        select(Dataset)
        .where(Dataset.id == dataset.id)
        .options(
            selectinload(Dataset.raw_evidences).selectinload(RawEvidence.normalized_evidence),
            selectinload(Dataset.opportunities).selectinload(Opportunity.score),
            selectinload(Dataset.opportunities).selectinload(Opportunity.research_handoff)
        )
    )
    result = await db_session.execute(stmt)
    fetched_dataset = result.scalar_one()

    assert len(fetched_dataset.raw_evidences) == 1
    assert fetched_dataset.raw_evidences[0].source_platform == "reddit"
    assert fetched_dataset.raw_evidences[0].normalized_evidence is not None
    assert fetched_dataset.raw_evidences[0].normalized_evidence.relevance_label == "RELEVANT"
    assert len(fetched_dataset.opportunities) == 1
    assert fetched_dataset.opportunities[0].score.final_opportunity_score == 83.5
    assert fetched_dataset.opportunities[0].research_handoff is not None
