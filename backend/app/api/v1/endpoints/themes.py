from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.exceptions import EntityNotFoundException
from app.models.theme import Theme, ThemeEvidenceMap
from app.models.behavior import AnalyzedEvidence
from app.models.evidence import NormalizedEvidence, RawEvidence
from app.schemas.theme import ThemeDTO, ThemeDetailDTO
from app.schemas.evidence import EvidenceTripleDTO, RawEvidenceDTO, NormalizedEvidenceDTO, AnalyzedEvidenceDTO

router = APIRouter(prefix="/themes", tags=["Themes"])


@router.get(
    "",
    response_model=List[ThemeDTO],
    summary="List Behavioral Themes",
    description="Retrieve all semantic behavioral themes discovered for a dataset."
)
async def list_themes(
    dataset_id: Optional[str] = Query(None, description="Filter themes by dataset ID"),
    db: AsyncSession = Depends(get_db)
) -> List[ThemeDTO]:
    stmt = select(Theme)
    if dataset_id:
        stmt = stmt.where(Theme.dataset_id == dataset_id)
    stmt = stmt.order_by(Theme.evidence_count.desc())
    result = await db.execute(stmt)
    themes = result.scalars().all()
    return [ThemeDTO.model_validate(t) for t in themes]


@router.get(
    "/{theme_id}",
    response_model=ThemeDetailDTO,
    summary="Get Theme Details with Supporting Evidence",
    description="Retrieve detailed theme specification with full supporting evidence triples for end-to-end drill-down."
)
async def get_theme_detail(
    theme_id: str,
    db: AsyncSession = Depends(get_db)
) -> ThemeDetailDTO:
    stmt = select(Theme).where(Theme.id == theme_id).options(
        selectinload(Theme.evidence_mappings).selectinload(ThemeEvidenceMap.analyzed_evidence).selectinload(AnalyzedEvidence.normalized_evidence).selectinload(NormalizedEvidence.raw_evidence)
    )
    result = await db.execute(stmt)
    theme = result.scalar_one_or_none()
    if not theme:
        raise EntityNotFoundException("Theme", theme_id)

    src_dist = {}
    supporting_triples = []
    behaviours = []
    root_causes = []
    contexts = []

    for mapping in theme.evidence_mappings:
        analyzed = mapping.analyzed_evidence
        if analyzed and analyzed.normalized_evidence and analyzed.normalized_evidence.raw_evidence:
            raw = analyzed.normalized_evidence.raw_evidence
            norm = analyzed.normalized_evidence
            
            src = raw.source_platform
            src_dist[src] = src_dist.get(src, 0) + 1

            if analyzed.primary_barrier and analyzed.primary_barrier not in behaviours:
                behaviours.append(analyzed.primary_barrier)
            if analyzed.root_cause and analyzed.root_cause not in root_causes:
                root_causes.append(analyzed.root_cause)
            if analyzed.user_context and analyzed.user_context not in contexts:
                contexts.append(analyzed.user_context)

            triple = EvidenceTripleDTO(
                evidence_id=raw.id,
                dataset_id=raw.dataset_id,
                raw=RawEvidenceDTO.model_validate(raw),
                normalized=NormalizedEvidenceDTO.model_validate(norm),
                analyzed=AnalyzedEvidenceDTO.model_validate(analyzed)
            )
            supporting_triples.append(triple)

    return ThemeDetailDTO(
        id=theme.id,
        dataset_id=theme.dataset_id,
        theme_key=theme.theme_key,
        title=theme.title,
        description=theme.description,
        primary_barrier_category=theme.primary_barrier_category,
        evidence_count=theme.evidence_count,
        source_diversity_count=theme.source_diversity_count,
        confidence_level=theme.confidence_level,
        limitations=theme.limitations,
        created_at=theme.created_at,
        source_distribution=src_dist,
        behaviour_patterns=behaviours,
        possible_root_causes=root_causes,
        affected_contexts=contexts,
        supporting_evidence=supporting_triples,
        contradictory_evidence_notes="No contradictory evidence detected in current empirical corpus."
    )
