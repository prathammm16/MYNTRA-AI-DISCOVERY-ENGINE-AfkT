from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.exceptions import EntityNotFoundException
from app.services.discovery_service import DiscoveryService
from app.models.theme import Theme
from app.models.opportunity import Opportunity
from app.schemas.theme import ThemeDTO
from app.schemas.opportunity import OpportunityDTO, OpportunityScoreDTO
from app.schemas.discovery import DiscoveryRunResponseDTO, DiscoverySummaryDTO

router = APIRouter(prefix="/discovery", tags=["Discovery Engine"])


@router.post(
    "/{dataset_id}/run",
    response_model=DiscoveryRunResponseDTO,
    status_code=status.HTTP_200_OK,
    summary="Execute Phase 3 Discovery Pipeline",
    description="Run semantic behavioral theming, metric tree mapping, opportunity generation, and deterministic ranking."
)
async def run_discovery(
    dataset_id: str,
    db: AsyncSession = Depends(get_db)
) -> DiscoveryRunResponseDTO:
    service = DiscoveryService(db=db)
    themes, opportunities = await service.run_discovery_pipeline(dataset_id)
    return DiscoveryRunResponseDTO(
        dataset_id=dataset_id,
        themes_count=len(themes),
        opportunities_count=len(opportunities),
        status="COMPLETED",
        message=f"Discovered {len(themes)} behavioural themes and created {len(opportunities)} ranked opportunities."
    )


@router.get(
    "/{dataset_id}/summary",
    response_model=DiscoverySummaryDTO,
    summary="Get Discovery Overview & Ranked Opportunities",
    description="Retrieve comprehensive discovery summary including dataset overview, themes, and ranked opportunity scorecards."
)
async def get_discovery_summary(
    dataset_id: str,
    db: AsyncSession = Depends(get_db)
) -> DiscoverySummaryDTO:
    service = DiscoveryService(db=db)
    overview = await service.get_discovery_overview(dataset_id)

    # Fetch Themes
    stmt_t = select(Theme).where(Theme.dataset_id == dataset_id).order_by(Theme.evidence_count.desc())
    themes_res = await db.execute(stmt_t)
    themes = themes_res.scalars().all()

    # Fetch Ranked Opportunities with Scores
    stmt_o = select(Opportunity).where(Opportunity.dataset_id == dataset_id).options(
        selectinload(Opportunity.score)
    ).order_by(Opportunity.rank.asc())
    opps_res = await db.execute(stmt_o)
    opps = opps_res.scalars().all()

    opp_dtos = []
    for o in opps:
        s_dto = OpportunityScoreDTO.model_validate(o.score) if o.score else None
        o_dto = OpportunityDTO(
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
        )
        opp_dtos.append(o_dto)

    return DiscoverySummaryDTO(
        dataset_id=dataset_id,
        total_records_analyzed=overview["total_records_analyzed"],
        source_distribution=overview["source_distribution"],
        themes=[ThemeDTO.model_validate(t) for t in themes],
        ranked_opportunities=opp_dtos,
        methodology_summary=overview["methodology_summary"]
    )
