from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.exceptions import ValidationException
from app.models.survey import NormalizedSurveyResponse
from app.services.survey_service import SurveyService
from app.schemas.survey import (
    SurveyUploadResponseDTO,
    SurveyResponseItemDTO,
    SurveySummaryAnalysisDTO,
    SurveySynthesisComparisonDTO
)

router = APIRouter(prefix="/survey", tags=["Primary Research Survey"])


@router.post(
    "/upload",
    response_model=SurveyUploadResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Upload Google Form Survey Export (CSV or Excel)",
    description="Upload and import genuine Google Forms survey responses (.csv or .xlsx). Immutably saves raw responses, deduplicates via SHA-256, and normalizes behavioural signals."
)
async def upload_survey_responses(
    file: UploadFile = File(..., description="Google Form export file (.csv or .xlsx)"),
    db: AsyncSession = Depends(get_db)
) -> SurveyUploadResponseDTO:
    if not file.filename:
        raise ValidationException("File must have a valid filename.")
        
    fn_lower = file.filename.lower()
    if not (fn_lower.endswith(".csv") or fn_lower.endswith(".xlsx") or fn_lower.endswith(".xls")):
        raise ValidationException("File must be a .csv or .xlsx Google Form export.")

    content_bytes = await file.read()
    service = SurveyService(db=db)
    return await service.import_google_form_export(
        file_bytes=content_bytes,
        filename=file.filename
    )


@router.get(
    "/summary",
    response_model=SurveySummaryAnalysisDTO,
    summary="Get Survey Analysis & Outcome Breakdown",
    description="Retrieve aggregated findings across all real survey responses. Returns 'Awaiting Real Google Form Survey Data' if no survey export has been uploaded."
)
async def get_survey_summary(
    db: AsyncSession = Depends(get_db)
) -> SurveySummaryAnalysisDTO:
    service = SurveyService(db=db)
    return await service.analyze_survey_responses()


@router.get(
    "/responses",
    response_model=List[SurveyResponseItemDTO],
    summary="List Normalized Survey Responses",
    description="Retrieve individual normalized survey responses with optional eligibility filtering."
)
async def list_survey_responses(
    eligible_only: bool = Query(True, description="Filter for eligible Myntra fashion shoppers only"),
    limit: int = Query(100, ge=1, le=500, description="Max responses to return"),
    db: AsyncSession = Depends(get_db)
) -> List[SurveyResponseItemDTO]:
    stmt = select(NormalizedSurveyResponse)
    if eligible_only:
        stmt = stmt.where(
            NormalizedSurveyResponse.is_eligible == True,
            NormalizedSurveyResponse.is_duplicate == False
        )
    stmt = stmt.order_by(NormalizedSurveyResponse.created_at.desc()).limit(limit)
    res = await db.execute(stmt)
    records = res.scalars().all()
    return [SurveyResponseItemDTO.model_validate(r) for r in records]


@router.get(
    "/synthesis",
    response_model=SurveySynthesisComparisonDTO,
    summary="Get Phase 3 AI Discovery vs Primary Survey Synthesis",
    description="Retrieve synthesis comparison comparing AI discovery signals against primary survey evidence."
)
async def get_survey_synthesis(
    db: AsyncSession = Depends(get_db)
) -> SurveySynthesisComparisonDTO:
    service = SurveyService(db=db)
    return await service.get_synthesis_comparison()
