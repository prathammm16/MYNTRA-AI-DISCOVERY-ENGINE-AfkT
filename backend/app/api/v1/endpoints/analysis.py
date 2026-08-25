from fastapi import APIRouter, Depends, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db, AsyncSessionLocal
from app.core.exceptions import EntityNotFoundException
from app.models.dataset import Dataset
from app.services.extraction_service import ExtractionService
from app.schemas.analysis import AnalysisTriggerResponseDTO, AnalysisStatusDTO

router = APIRouter(tags=["Analysis"])


async def _run_extraction_background(dataset_id: str):
    """Background task runner with its own async session."""
    async with AsyncSessionLocal() as session:
        service = ExtractionService(db=session)
        await service.run_pipeline_for_dataset(dataset_id)


@router.post(
    "/datasets/{dataset_id}/analyze",
    response_model=AnalysisTriggerResponseDTO,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Trigger Phase 2 Analysis Pipeline",
    description="Trigger normalization, SHA-256 deduplication, relevance filtering, and multi-field behavioral extraction."
)
async def trigger_dataset_analysis(
    dataset_id: str,
    background_tasks: BackgroundTasks,
    sync: bool = False,
    db: AsyncSession = Depends(get_db)
) -> AnalysisTriggerResponseDTO:
    stmt = select(Dataset).where(Dataset.id == dataset_id)
    result = await db.execute(stmt)
    dataset = result.scalar_one_or_none()
    if not dataset:
        raise EntityNotFoundException("Dataset", dataset_id)

    if sync:
        service = ExtractionService(db=db)
        await service.run_pipeline_for_dataset(dataset_id)
        return AnalysisTriggerResponseDTO(
            dataset_id=dataset_id,
            status="COMPLETED",
            message="Dataset analysis completed synchronously."
        )

    # Dispatch to background task worker
    dataset.status = "PROCESSING"
    await db.commit()
    background_tasks.add_task(_run_extraction_background, dataset_id)

    return AnalysisTriggerResponseDTO(
        dataset_id=dataset_id,
        status="PROCESSING",
        message="Dataset analysis job dispatched successfully."
    )


@router.get(
    "/analysis/{dataset_id}/status",
    response_model=AnalysisStatusDTO,
    summary="Get Analysis Status",
    description="Retrieve real-time processing status and progress for a dataset."
)
async def get_analysis_status(
    dataset_id: str,
    db: AsyncSession = Depends(get_db)
) -> AnalysisStatusDTO:
    stmt = select(Dataset).where(Dataset.id == dataset_id)
    result = await db.execute(stmt)
    dataset = result.scalar_one_or_none()
    if not dataset:
        raise EntityNotFoundException("Dataset", dataset_id)

    progress = 0.0
    if dataset.total_records > 0:
        progress = round((dataset.processed_records / dataset.total_records) * 100.0, 1)
    if dataset.status == "COMPLETED":
        progress = 100.0

    return AnalysisStatusDTO(
        dataset_id=dataset.id,
        status=dataset.status,
        total_records=dataset.total_records,
        processed_records=dataset.processed_records,
        relevant_records=dataset.relevant_records,
        progress_percentage=progress,
        error_message=dataset.error_message
    )
