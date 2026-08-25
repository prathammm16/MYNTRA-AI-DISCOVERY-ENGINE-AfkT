from typing import List, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.dataset import Dataset
from app.models.evidence import RawEvidence, NormalizedEvidence
from app.models.theme import Theme
from app.models.opportunity import Opportunity
from app.services.theming_service import ThemingService
from app.services.scoring_service import ScoringService
from app.core.exceptions import EntityNotFoundException
from app.core.logging import logger


class DiscoveryService:
    """Orchestrates Phase 3 discovery pipeline: Semantic Theming -> Metric Tree Mapping -> Deterministic Scoring."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.theming_service = ThemingService(db=db)
        self.scoring_service = ScoringService(db=db)

    async def run_discovery_pipeline(self, dataset_id: str) -> Tuple[List[Theme], List[Opportunity]]:
        """Execute Phase 3 pipeline for the given dataset."""
        # 1. Verify dataset exists
        stmt = select(Dataset).where(Dataset.id == dataset_id)
        res = await self.db.execute(stmt)
        dataset = res.scalar_one_or_none()
        if not dataset:
            raise EntityNotFoundException("Dataset", dataset_id)

        # 2. Step 1: Semantic Theming
        logger.info(f"Starting Semantic Theming for dataset '{dataset_id}'...")
        themes = await self.theming_service.discover_themes_for_dataset(dataset_id)

        # 3. Step 2: Opportunity Generation & Deterministic Scoring
        logger.info(f"Starting Opportunity Generation & Scoring for dataset '{dataset_id}'...")
        opportunities = await self.scoring_service.create_and_score_opportunities(dataset_id)

        logger.info(f"Phase 3 discovery completed for dataset '{dataset_id}': {len(themes)} themes, {len(opportunities)} opportunities.")
        return themes, opportunities

    async def get_discovery_overview(self, dataset_id: str) -> Dict[str, Any]:
        """Fetch complete discovery overview metrics for a dataset."""
        # Dataset
        stmt_d = select(Dataset).where(Dataset.id == dataset_id)
        res_d = await self.db.execute(stmt_d)
        dataset = res_d.scalar_one_or_none()
        if not dataset:
            raise EntityNotFoundException("Dataset", dataset_id)

        # Raw Source distribution
        stmt_src = select(RawEvidence.source_platform, func.count(RawEvidence.id)).where(
            RawEvidence.dataset_id == dataset_id
        ).group_by(RawEvidence.source_platform)
        src_dist = dict((await self.db.execute(stmt_src)).all())

        # Total Analyzed records
        stmt_norm = select(func.count(NormalizedEvidence.id)).where(
            NormalizedEvidence.dataset_id == dataset_id,
            NormalizedEvidence.relevance_label.in_(["RELEVANT", "PARTIALLY_RELEVANT"]),
            NormalizedEvidence.is_duplicate == False
        )
        total_analyzed = (await self.db.execute(stmt_norm)).scalar_one()

        return {
            "dataset_id": dataset.id,
            "dataset_name": dataset.name,
            "total_records_analyzed": total_analyzed,
            "source_distribution": src_dist,
            "methodology_summary": {
                "metric": "30-Day Wishlist-to-Purchase Conversion",
                "scoring_model": "Deterministic Weighted Matrix (0.25*EF + 0.25*MP + 0.20*SD + 0.15*UI + 0.15*FE)",
                "reproducibility": "100% Deterministic (Zero LLM Hallucinated Numeric Scores)"
            }
        }
