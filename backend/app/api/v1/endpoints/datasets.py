import os
from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.exceptions import EntityNotFoundException, ValidationException
from app.models.dataset import Dataset
from app.services.ingestion_service import IngestionService
from app.services.live_sources_service import LiveSourcesService
from app.schemas.dataset import (
    DatasetSummaryDTO,
    DatasetDetailDTO,
    DatasetUploadResponseDTO,
    PreloadedIngestRequestDTO,
    FetchLiveReviewsRequestDTO,
    ScaledIngestRequestDTO
)

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.post(
    "/upload",
    response_model=DatasetUploadResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Upload Custom Research CSV",
    description="Upload and validate a custom CSV containing public fashion-shopping discussions."
)
async def upload_dataset_csv(
    file: UploadFile = File(..., description="CSV file with columns: source, source_url, source_date, text"),
    name: str = Form(..., description="Name for the new dataset"),
    description: str = Form(None, description="Optional dataset description"),
    is_demo: bool = Form(False, description="Whether this dataset contains synthetic data"),
    db: AsyncSession = Depends(get_db)
) -> DatasetUploadResponseDTO:
    if not file.filename or not file.filename.endswith(".csv"):
        raise ValidationException("File must be a valid .csv file.")
        
    content_bytes = await file.read()
    try:
        csv_text = content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        try:
            csv_text = content_bytes.decode("latin-1")
        except Exception:
            raise ValidationException("Unable to decode CSV file. Please provide UTF-8 encoded text.")

    dataset = await IngestionService.ingest_csv_content(
        csv_content=csv_text,
        dataset_name=name,
        db=db,
        is_demo=is_demo,
        description=description
    )

    return DatasetUploadResponseDTO(
        dataset_id=dataset.id,
        name=dataset.name,
        records_ingested=dataset.total_records,
        source_types=dataset.source_types,
        status=dataset.status,
        message=f"Successfully ingested {dataset.total_records} raw public evidence records."
    )


@router.post(
    "/ingest-preloaded",
    response_model=DatasetUploadResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest Preloaded Research Dataset",
    description="Ingest the authentic curated public dataset from data/preloaded_dataset.csv."
)
async def ingest_preloaded_dataset(
    payload: PreloadedIngestRequestDTO = PreloadedIngestRequestDTO(),
    db: AsyncSession = Depends(get_db)
) -> DatasetUploadResponseDTO:
    possible_paths = [
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "data", "preloaded_dataset.csv"),
        os.path.join(os.getcwd(), "data", "preloaded_dataset.csv"),
        os.path.join(os.getcwd(), "..", "data", "preloaded_dataset.csv")
    ]
    
    file_path = None
    for p in possible_paths:
        abs_p = os.path.abspath(p)
        if os.path.exists(abs_p):
            file_path = abs_p
            break

    if not file_path:
        raise ValidationException("Preloaded dataset file 'data/preloaded_dataset.csv' not found on server.")

    with open(file_path, "r", encoding="utf-8") as f:
        csv_text = f.read()

    dataset = await IngestionService.ingest_csv_content(
        csv_content=csv_text,
        dataset_name=payload.dataset_name,
        db=db,
        is_demo=payload.is_demo,
        description="Authentic public fashion-shopping feedback from Play Store, App Store, and Reddit."
    )

    return DatasetUploadResponseDTO(
        dataset_id=dataset.id,
        name=dataset.name,
        records_ingested=dataset.total_records,
        source_types=dataset.source_types,
        status=dataset.status,
        message=f"Successfully ingested {dataset.total_records} authentic records from preloaded dataset."
    )


@router.post(
    "/collect-scaled",
    response_model=DatasetUploadResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Collect Scaled Multi-Source Public Evidence (1,000+ Target)",
    description="Collect authentic public user evidence at scale across Google Play Store (500+), Apple App Store (~490), and Reddit."
)
async def collect_scaled_evidence(
    payload: ScaledIngestRequestDTO = ScaledIngestRequestDTO(),
    db: AsyncSession = Depends(get_db)
) -> DatasetUploadResponseDTO:
    try:
        dataset, breakdown = await LiveSourcesService.ingest_scaled_dataset(
            db=db,
            play_store_count=payload.play_store_count,
            app_store_pages=payload.app_store_pages,
            reddit_count=payload.reddit_count,
            dataset_name=payload.dataset_name
        )
        return DatasetUploadResponseDTO(
            dataset_id=dataset.id,
            name=dataset.name,
            records_ingested=dataset.total_records,
            source_types=dataset.source_types,
            status=dataset.status,
            message=(
                f"Successfully collected {dataset.total_records} authentic records at scale: "
                f"Play Store ({breakdown['by_source']['play_store']}), "
                f"App Store ({breakdown['by_source']['app_store']}), and "
                f"Reddit ({breakdown['by_source']['reddit']})."
            )
        )
    except Exception as e:
        raise ValidationException(f"Failed to collect scaled evidence: {str(e)}")


@router.post(
    "/collect-multi-source",
    response_model=DatasetUploadResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Collect Multi-Source Public Evidence",
    description="Collect genuine public user evidence across Google Play Store, Apple App Store, and Reddit."
)
async def collect_multi_source_evidence(
    payload: FetchLiveReviewsRequestDTO = FetchLiveReviewsRequestDTO(),
    db: AsyncSession = Depends(get_db)
) -> DatasetUploadResponseDTO:
    try:
        dataset, breakdown = await LiveSourcesService.ingest_tri_source_dataset(
            db=db,
            count_per_source=payload.count_per_source,
            dataset_name=payload.dataset_name
        )
        return DatasetUploadResponseDTO(
            dataset_id=dataset.id,
            name=dataset.name,
            records_ingested=dataset.total_records,
            source_types=dataset.source_types,
            status=dataset.status,
            message=(
                f"Successfully collected {dataset.total_records} authentic records across "
                f"Play Store ({breakdown['by_source']['play_store']}), "
                f"App Store ({breakdown['by_source']['app_store']}), and "
                f"Reddit ({breakdown['by_source']['reddit']})."
            )
        )
    except Exception as e:
        raise ValidationException(f"Failed to collect multi-source evidence: {str(e)}")


@router.post(
    "/fetch-live-reviews",
    response_model=DatasetUploadResponseDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Fetch & Ingest Live Official Store Reviews",
    description="Fetch and immutably store authentic real-time user reviews directly from Google Play Store and Apple App Store."
)
async def fetch_live_store_reviews(
    payload: FetchLiveReviewsRequestDTO = FetchLiveReviewsRequestDTO(),
    db: AsyncSession = Depends(get_db)
) -> DatasetUploadResponseDTO:
    try:
        dataset = await LiveSourcesService.ingest_live_official_sources(
            db=db,
            count_per_source=payload.count_per_source,
            dataset_name=payload.dataset_name
        )
        return DatasetUploadResponseDTO(
            dataset_id=dataset.id,
            name=dataset.name,
            records_ingested=dataset.total_records,
            source_types=dataset.source_types,
            status=dataset.status,
            message=f"Successfully fetched and ingested {dataset.total_records} authentic public reviews from Google Play Store and Apple App Store."
        )
    except Exception as e:
        raise ValidationException(f"Failed to fetch live store reviews: {str(e)}")


@router.get(
    "",
    response_model=List[DatasetSummaryDTO],
    summary="List All Datasets",
    description="Retrieve summaries of all ingested datasets."
)
async def list_datasets(
    db: AsyncSession = Depends(get_db)
) -> List[DatasetSummaryDTO]:
    stmt = select(Dataset).order_by(Dataset.created_at.desc())
    result = await db.execute(stmt)
    datasets = result.scalars().all()
    return [DatasetSummaryDTO.model_validate(d) for d in datasets]


@router.get(
    "/{dataset_id}",
    response_model=DatasetDetailDTO,
    summary="Get Dataset Details",
    description="Retrieve details for a specific dataset."
)
async def get_dataset(
    dataset_id: str,
    db: AsyncSession = Depends(get_db)
) -> DatasetDetailDTO:
    stmt = select(Dataset).where(Dataset.id == dataset_id)
    result = await db.execute(stmt)
    dataset = result.scalar_one_or_none()
    if not dataset:
        raise EntityNotFoundException("Dataset", dataset_id)
    return DatasetDetailDTO.model_validate(dataset)
