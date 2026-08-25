from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class DatasetSummaryDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str = Field(..., description="Unique dataset identifier")
    name: str = Field(..., description="Dataset name")
    source_types: List[str] = Field(default_factory=list, description="Source platforms included")
    description: Optional[str] = Field(None, description="Dataset description")
    is_demo: bool = Field(False, description="Flag indicating whether data is synthetic or real")
    total_records: int = Field(0, description="Total ingested raw records")
    processed_records: int = Field(0, description="Count of normalized and analyzed records")
    relevant_records: int = Field(0, description="Count of relevant records")
    status: str = Field("PENDING", description="Processing status (PENDING, PROCESSING, COMPLETED, FAILED)")
    error_message: Optional[str] = Field(None, description="Error details if processing failed")
    created_at: datetime = Field(..., description="Ingestion timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class DatasetDetailDTO(DatasetSummaryDTO):
    pass


class DatasetUploadResponseDTO(BaseModel):
    dataset_id: str
    name: str
    records_ingested: int
    source_types: List[str]
    status: str
    message: str


class PreloadedIngestRequestDTO(BaseModel):
    dataset_name: str = Field(default="Myntra Public Research Dataset (Core Tier)", description="Name for the ingested dataset")
    is_demo: bool = Field(default=False, description="Whether this dataset is marked demo/synthetic")


class FetchLiveReviewsRequestDTO(BaseModel):
    count_per_source: int = Field(default=10, ge=1, le=50, description="Number of reviews to fetch per official app store")
    dataset_name: Optional[str] = Field(None, description="Optional custom name for the ingested dataset batch")


class ScaledIngestRequestDTO(BaseModel):
    play_store_count: int = Field(default=600, ge=50, le=2000, description="Target review count for Google Play Store")
    app_store_pages: int = Field(default=10, ge=1, le=10, description="Number of paginated RSS pages for Apple App Store (up to 10 pages / ~500 reviews)")
    reddit_count: int = Field(default=150, ge=10, le=300, description="Target count for Reddit fashion discussions")
    dataset_name: Optional[str] = Field(None, description="Optional custom name for the scaled dataset")
