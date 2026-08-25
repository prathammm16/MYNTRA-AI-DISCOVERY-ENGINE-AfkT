from abc import ABC, abstractmethod
from typing import List, Dict, Any
from app.schemas.extraction import RelevanceBatchOutput, BehavioralBatchOutput


class BaseLLMService(ABC):
    """Abstract interface for AI analysis and structured extraction."""

    @abstractmethod
    async def classify_relevance_batch(
        self,
        records: List[Dict[str, Any]]
    ) -> RelevanceBatchOutput:
        """Classify relevance of a batch of evidence records."""
        pass

    @abstractmethod
    async def extract_behavior_batch(
        self,
        records: List[Dict[str, Any]]
    ) -> BehavioralBatchOutput:
        """Extract multi-dimensional behavioral signals from a batch of relevant evidence records."""
        pass
