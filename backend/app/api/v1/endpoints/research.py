from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.dataset import Dataset
from app.services.research_service import ResearchService
from app.schemas.research import (
    ResearchCandidateDTO,
    SegmentHypothesisDTO,
    ScreenerCriteriaDTO,
    InterviewGuideDTO,
    ParticipantCaptureDTO,
    ResearchSynthesisFrameworkDTO
)

router = APIRouter(prefix="/research", tags=["Primary Research Preparation"])


@router.get(
    "/candidates",
    response_model=List[ResearchCandidateDTO],
    summary="Get Top 2-3 Research Candidates",
    description="Retrieve the prioritized research candidates for primary user interview validation (marked RESEARCH CANDIDATE — NOT VALIDATED)."
)
async def get_research_candidates(
    dataset_id: Optional[str] = Query(None, description="Dataset ID (defaults to latest dataset)"),
    limit: int = Query(3, ge=2, le=5, description="Number of candidates to retrieve"),
    db: AsyncSession = Depends(get_db)
) -> List[ResearchCandidateDTO]:
    if not dataset_id:
        stmt = select(Dataset).order_by(Dataset.created_at.desc()).limit(1)
        res = await db.execute(stmt)
        dataset = res.scalar_one_or_none()
        if not dataset:
            return []
        dataset_id = dataset.id

    service = ResearchService(db=db)
    try:
        return await service.get_top_research_candidates(dataset_id=dataset_id, limit=limit)
    except Exception:
        return []


@router.get(
    "/segment-hypotheses",
    response_model=List[SegmentHypothesisDTO],
    summary="Get Behavioural Segment Hypotheses",
    description="Retrieve evidence-backed behavioural segment hypotheses for primary research testing."
)
async def get_segment_hypotheses(
    db: AsyncSession = Depends(get_db)
) -> List[SegmentHypothesisDTO]:
    service = ResearchService(db=db)
    return service.get_segment_hypotheses()


@router.get(
    "/screener",
    response_model=ScreenerCriteriaDTO,
    summary="Get Participant Recruitment Screener",
    description="Retrieve participant recruitment screener questions, qualifying criteria, and candidate fit mapping."
)
async def get_screener_criteria(
    db: AsyncSession = Depends(get_db)
) -> ScreenerCriteriaDTO:
    service = ResearchService(db=db)
    return service.get_screener_criteria()


@router.get(
    "/interview-guide",
    response_model=InterviewGuideDTO,
    summary="Get Semi-Structured Behavioural Interview Guide",
    description="Retrieve 6-part behavioural interview guide focused on past actual wishlist journeys and neutral probes."
)
async def get_interview_guide(
    db: AsyncSession = Depends(get_db)
) -> InterviewGuideDTO:
    service = ResearchService(db=db)
    return service.get_interview_guide()


@router.get(
    "/capture-template",
    response_model=ParticipantCaptureDTO,
    summary="Get Structured Interview Evidence Capture Template",
    description="Retrieve empty structured template for recording primary user interview transcripts (pre-filled to 'Awaiting Real Interview Data')."
)
async def get_capture_template(
    participant_id: str = Query("P1", description="Participant Identifier (e.g. P1..P6)"),
    db: AsyncSession = Depends(get_db)
) -> ParticipantCaptureDTO:
    service = ResearchService(db=db)
    return service.get_blank_capture_template(participant_id=participant_id)


@router.get(
    "/synthesis-framework",
    response_model=List[ResearchSynthesisFrameworkDTO],
    summary="Get Primary Research Synthesis Framework",
    description="Retrieve synthesis matrix comparing Phase 3 Discovery findings against Primary Research interview evidence."
)
async def get_synthesis_framework(
    db: AsyncSession = Depends(get_db)
) -> List[ResearchSynthesisFrameworkDTO]:
    service = ResearchService(db=db)
    return service.get_synthesis_framework()
