from typing import Optional, List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.exceptions import EntityNotFoundException
from app.models.evidence import RawEvidence, NormalizedEvidence
from app.models.behavior import AnalyzedEvidence
from app.schemas.evidence import (
    RawEvidenceDTO,
    NormalizedEvidenceDTO,
    AnalyzedEvidenceDTO,
    EvidenceTripleDTO,
    PaginatedEvidenceDTO
)

router = APIRouter(prefix="/evidence", tags=["Evidence"])


@router.get(
    "",
    response_model=PaginatedEvidenceDTO,
    summary="Faceted Evidence Explorer",
    description="Query raw, normalized, and analyzed evidence triples with multi-facet filters."
)
async def list_evidence(
    dataset_id: Optional[str] = Query(None, description="Filter by dataset ID"),
    source_platform: Optional[str] = Query(None, description="Filter by platform: play_store, reddit, app_store"),
    relevance_label: Optional[str] = Query(None, description="Filter by relevance: RELEVANT, PARTIALLY_RELEVANT, IRRELEVANT, UNCLEAR"),
    barrier_category: Optional[str] = Query(None, description="Filter by barrier category"),
    wishlist_intent: Optional[str] = Query(None, description="Filter by wishlist intent"),
    journey_stage: Optional[str] = Query(None, description="Filter by journey stage"),
    search: Optional[str] = Query(None, description="Search keyword in raw text"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
) -> PaginatedEvidenceDTO:
    # Build query on RawEvidence
    stmt = select(RawEvidence).options(
        selectinload(RawEvidence.normalized_evidence).selectinload(NormalizedEvidence.analyzed_evidence)
    )

    if dataset_id:
        stmt = stmt.where(RawEvidence.dataset_id == dataset_id)
    if source_platform:
        stmt = stmt.where(RawEvidence.source_platform == source_platform.lower())
    if search:
        stmt = stmt.where(RawEvidence.raw_text.ilike(f"%{search}%"))

    # Execute total count
    count_stmt = select(func.count(RawEvidence.id))
    if dataset_id:
        count_stmt = count_stmt.where(RawEvidence.dataset_id == dataset_id)
    if source_platform:
        count_stmt = count_stmt.where(RawEvidence.source_platform == source_platform.lower())
    if search:
        count_stmt = count_stmt.where(RawEvidence.raw_text.ilike(f"%{search}%"))

    total_count_res = await db.execute(count_stmt)
    total_items = total_count_res.scalar_one()

    # Pagination & Ordering
    offset = (page - 1) * page_size
    stmt = stmt.order_by(RawEvidence.created_at.desc()).offset(offset).limit(page_size)

    result = await db.execute(stmt)
    raw_records = result.scalars().all()

    items: List[EvidenceTripleDTO] = []
    for raw in raw_records:
        norm_dto = None
        analyzed_dto = None

        if raw.normalized_evidence:
            norm_dto = NormalizedEvidenceDTO.model_validate(raw.normalized_evidence)
            if raw.normalized_evidence.analyzed_evidence:
                analyzed_dto = AnalyzedEvidenceDTO.model_validate(raw.normalized_evidence.analyzed_evidence)

        # Apply secondary in-memory filters on extracted fields if requested
        if relevance_label and (not norm_dto or norm_dto.relevance_label != relevance_label):
            continue
        if barrier_category and (not analyzed_dto or analyzed_dto.barrier_category != barrier_category):
            continue
        if wishlist_intent and (not analyzed_dto or analyzed_dto.wishlist_intent != wishlist_intent):
            continue
        if journey_stage and (not analyzed_dto or analyzed_dto.journey_stage != journey_stage):
            continue

        raw_dto = RawEvidenceDTO.model_validate(raw)
        items.append(EvidenceTripleDTO(
            evidence_id=raw.id,
            dataset_id=raw.dataset_id,
            raw=raw_dto,
            normalized=norm_dto,
            analyzed=analyzed_dto
        ))

    return PaginatedEvidenceDTO(
        total=total_items,
        page=page,
        page_size=page_size,
        items=items
    )


@router.get(
    "/{evidence_id}",
    response_model=EvidenceTripleDTO,
    summary="Get Single Evidence Traceability Drill-down",
    description="Retrieve the complete Raw -> Normalized -> Analyzed evidence record for a specific ID."
)
async def get_single_evidence(
    evidence_id: str,
    db: AsyncSession = Depends(get_db)
) -> EvidenceTripleDTO:
    stmt = select(RawEvidence).where(RawEvidence.id == evidence_id).options(
        selectinload(RawEvidence.normalized_evidence).selectinload(NormalizedEvidence.analyzed_evidence)
    )
    result = await db.execute(stmt)
    raw = result.scalar_one_or_none()
    if not raw:
        raise EntityNotFoundException("RawEvidence", evidence_id)

    norm_dto = None
    analyzed_dto = None
    if raw.normalized_evidence:
        norm_dto = NormalizedEvidenceDTO.model_validate(raw.normalized_evidence)
        if raw.normalized_evidence.analyzed_evidence:
            analyzed_dto = AnalyzedEvidenceDTO.model_validate(raw.normalized_evidence.analyzed_evidence)

    return EvidenceTripleDTO(
        evidence_id=raw.id,
        dataset_id=raw.dataset_id,
        raw=RawEvidenceDTO.model_validate(raw),
        normalized=norm_dto,
        analyzed=analyzed_dto
    )
