from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class CopilotDecisionSupportDTO(BaseModel):
    decision: str  # BUY NOW / WAIT / MONITOR / INSUFFICIENT EVIDENCE
    confidence: str  # High / Medium / Low
    why: List[str] = Field(default_factory=list)
    evidence_used: List[str] = Field(default_factory=list)
    missing_information: List[str] = Field(default_factory=list)
    next_step: str


class CopilotProductCreateDTO(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=255)
    product_url: Optional[str] = Field(None, max_length=1024)
    current_price: float = Field(..., ge=0)
    original_price: Optional[float] = Field(None, ge=0)
    target_price: float = Field(..., ge=0)
    category: Optional[str] = Field(None, max_length=100)


class CopilotProductUpdateTargetDTO(BaseModel):
    target_price: float = Field(..., ge=0)


class CopilotProductDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    product_name: str
    product_url: Optional[str] = None
    current_price: float
    original_price: Optional[float] = None
    target_price: float
    is_monitoring: bool
    category: Optional[str] = None
    
    historical_prices: List[Dict[str, Any]] = Field(default_factory=list)
    size_statuses: Dict[str, str] = Field(default_factory=dict)
    review_insights: List[str] = Field(default_factory=list)
    
    is_demo: bool
    demo_scenario: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    decision_copilot_result: CopilotDecisionSupportDTO
