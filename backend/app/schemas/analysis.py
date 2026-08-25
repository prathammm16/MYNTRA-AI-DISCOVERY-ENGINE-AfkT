from typing import Optional
from pydantic import BaseModel, Field


class AnalysisTriggerResponseDTO(BaseModel):
    dataset_id: str
    status: str
    message: str


class AnalysisStatusDTO(BaseModel):
    dataset_id: str
    status: str  # 'PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'
    total_records: int
    processed_records: int
    relevant_records: int
    progress_percentage: float
    error_message: Optional[str] = None
