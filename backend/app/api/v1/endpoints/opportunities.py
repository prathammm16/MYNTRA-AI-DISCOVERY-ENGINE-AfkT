from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.exceptions import EntityNotFoundException
from app.models.opportunity import Opportunity, OpportunityScore
from app.models.theme import Theme, ThemeEvidenceMap
from app.models.behavior import AnalyzedEvidence
from app.models.evidence import NormalizedEvidence, RawEvidence
from app.schemas.opportunity import OpportunityDTO, OpportunityDetailDTO, OpportunityScoreDTO
from app.schemas.theme import ThemeDTO
from app.schemas.evidence import EvidenceTripleDTO, RawEvidenceDTO, NormalizedEvidenceDTO, AnalyzedEvidenceDTO

router = APIRouter(prefix="/opportunities", tags=["Opportunities"])


@router.get(
    "",
    response_model=List[OpportunityDTO],
    summary="List Ranked Opportunities",
    description="Retrieve all prioritized opportunity areas ranked deterministically by composite opportunity score."
)
async def list_opportunities(
    dataset_id: Optional[str] = Query(None, description="Filter opportunities by dataset ID"),
    db: AsyncSession = Depends(get_db)
) -> List[OpportunityDTO]:
    stmt = select(Opportunity).options(
        selectinload(Opportunity.score)
    )
    if dataset_id:
        stmt = stmt.where(Opportunity.dataset_id == dataset_id)
    stmt = stmt.order_by(Opportunity.rank.asc())

    result = await db.execute(stmt)
    opps = result.scalars().all()

    dtos = []
    for o in opps:
        s_dto = OpportunityScoreDTO.model_validate(o.score) if o.score else None
        dtos.append(OpportunityDTO(
            id=o.id,
            dataset_id=o.dataset_id,
            theme_id=o.theme_id,
            rank=o.rank,
            title=o.title,
            observed_behaviour=o.observed_behaviour,
            identified_barrier=o.identified_barrier,
            unmet_need=o.unmet_need,
            opportunity_description=o.opportunity_description,
            target_segment=o.target_segment,
            affected_product_outcome=o.affected_product_outcome,
            metric_connection_type=o.metric_connection_type,
            potential_metric_influence_rationale=o.potential_metric_influence_rationale,
            confidence_level=o.confidence_level,
            known_evidence_summary=o.known_evidence_summary,
            critical_unknowns=o.critical_unknowns,
            score=s_dto,
            created_at=o.created_at
        ))
    return dtos


@router.get(
    "/{opportunity_id}",
    response_model=OpportunityDetailDTO,
    summary="Get Opportunity Details with Linked Theme & Evidence Traceability",
    description="Retrieve full opportunity breakdown including score calculation explanation, linked theme, and underlying evidence triples."
)
async def get_opportunity_detail(
    opportunity_id: str,
    db: AsyncSession = Depends(get_db)
) -> OpportunityDetailDTO:
    stmt = select(Opportunity).where(Opportunity.id == opportunity_id).options(
        selectinload(Opportunity.score),
        selectinload(Opportunity.theme).selectinload(Theme.evidence_mappings).selectinload(ThemeEvidenceMap.analyzed_evidence).selectinload(AnalyzedEvidence.normalized_evidence).selectinload(NormalizedEvidence.raw_evidence)
    )
    result = await db.execute(stmt)
    opp = result.scalar_one_or_none()
    if not opp:
        raise EntityNotFoundException("Opportunity", opportunity_id)

    theme_dto = ThemeDTO.model_validate(opp.theme) if opp.theme else None
    score_dto = OpportunityScoreDTO.model_validate(opp.score) if opp.score else None

    supporting_triples = []
    if opp.theme:
        for mapping in opp.theme.evidence_mappings:
            analyzed = mapping.analyzed_evidence
            if analyzed and analyzed.normalized_evidence and analyzed.normalized_evidence.raw_evidence:
                raw = analyzed.normalized_evidence.raw_evidence
                norm = analyzed.normalized_evidence
                triple = EvidenceTripleDTO(
                    evidence_id=raw.id,
                    dataset_id=raw.dataset_id,
                    raw=RawEvidenceDTO.model_validate(raw),
                    normalized=NormalizedEvidenceDTO.model_validate(norm),
                    analyzed=AnalyzedEvidenceDTO.model_validate(analyzed)
                )
                supporting_triples.append(triple)

    return OpportunityDetailDTO(
        id=opp.id,
        dataset_id=opp.dataset_id,
        theme_id=opp.theme_id,
        rank=opp.rank,
        title=opp.title,
        observed_behaviour=opp.observed_behaviour,
        identified_barrier=opp.identified_barrier,
        unmet_need=opp.unmet_need,
        opportunity_description=opp.opportunity_description,
        target_segment=opp.target_segment,
        affected_product_outcome=opp.affected_product_outcome,
        metric_connection_type=opp.metric_connection_type,
        potential_metric_influence_rationale=opp.potential_metric_influence_rationale,
        confidence_level=opp.confidence_level,
        known_evidence_summary=opp.known_evidence_summary,
        critical_unknowns=opp.critical_unknowns,
        score=score_dto,
        created_at=opp.created_at,
        theme=theme_dto,
        supporting_evidence=supporting_triples,
        assumptions=[
            "Assuming public sentiment on sizing discrepancies represents broader shopping cohort friction.",
            "Assuming return fee friction directly reduces willingness to experiment with unfamiliar brands."
        ],
        contradictory_evidence_notes="Some shoppers use offline mall visits or YouTube try-ons as workarounds rather than completely abandoning the brand.",
        risks_and_limitations="Requires primary user interviews to validate exact threshold of size chart ambiguity."
    )
