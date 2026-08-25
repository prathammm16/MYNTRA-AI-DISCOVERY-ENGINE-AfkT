from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload

from app.models.dataset import Dataset
from app.models.evidence import RawEvidence, NormalizedEvidence
from app.models.behavior import AnalyzedEvidence
from app.services.cleaner_service import CleanerService
from app.ai.gemini_service import GeminiLLMService
from app.core.logging import logger


class ExtractionService:
    """Orchestrates normalization, relevance filtering, and behavioral extraction."""

    BATCH_SIZE = 25

    def __init__(self, db: AsyncSession, llm_service: Optional[GeminiLLMService] = None):
        self.db = db
        self.llm = llm_service or GeminiLLMService()

    async def run_pipeline_for_dataset(self, dataset_id: str) -> Dataset:
        """Execute Phase 2 pipeline for all raw records in the specified dataset."""
        # 1. Fetch Dataset
        stmt = select(Dataset).where(Dataset.id == dataset_id).options(
            selectinload(Dataset.raw_evidences),
            selectinload(Dataset.normalized_evidences)
        )
        result = await self.db.execute(stmt)
        dataset = result.scalar_one_or_none()
        
        if not dataset:
            raise ValueError(f"Dataset with ID '{dataset_id}' not found.")

        dataset.status = "PROCESSING"
        dataset.error_message = None
        await self.db.commit()

        try:
            # 2. Normalization & Deduplication (if not already normalized)
            existing_norm_raw_ids = {n.raw_evidence_id for n in dataset.normalized_evidences}
            unnormalized_raws = [r for r in dataset.raw_evidences if r.id not in existing_norm_raw_ids]

            if unnormalized_raws:
                existing_hashes = {n.text_hash for n in dataset.normalized_evidences}
                new_norms = CleanerService.process_raw_records(unnormalized_raws, existing_hashes)
                for norm in new_norms:
                    self.db.add(norm)
                await self.db.flush()

            # Refresh normalized evidences
            stmt_norms = select(NormalizedEvidence).where(
                NormalizedEvidence.dataset_id == dataset_id
            ).options(selectinload(NormalizedEvidence.raw_evidence))
            norms_result = await self.db.execute(stmt_norms)
            all_norms = list(norms_result.scalars().all())

            # 3. Batch Relevance Classification (for records that are UNCLEAR)
            unclassified_norms = [n for n in all_norms if n.relevance_label == "UNCLEAR"]
            for i in range(0, len(unclassified_norms), self.BATCH_SIZE):
                batch = unclassified_norms[i:i + self.BATCH_SIZE]
                batch_payload = [
                    {
                        "source_platform": n.raw_evidence.source_platform if n.raw_evidence else "public_forum",
                        "category": n.raw_evidence.category if n.raw_evidence else "General",
                        "normalized_text": n.normalized_text
                    }
                    for n in batch
                ]
                
                rel_output = await self.llm.classify_relevance_batch(batch_payload)
                
                for item in rel_output.items:
                    if 0 <= item.record_index < len(batch):
                        norm_rec = batch[item.record_index]
                        norm_rec.relevance_label = item.relevance_label
                        norm_rec.relevance_confidence = item.confidence
                        norm_rec.relevance_reasoning = item.reasoning

                await self.db.flush()

            # 4. Behavioral Extraction for Relevant / Partially Relevant non-duplicate records
            stmt_analyzed = select(AnalyzedEvidence.normalized_evidence_id).where(
                AnalyzedEvidence.dataset_id == dataset_id
            )
            analyzed_ids_res = await self.db.execute(stmt_analyzed)
            already_analyzed_ids = set(analyzed_ids_res.scalars().all())

            to_extract = [
                n for n in all_norms 
                if n.id not in already_analyzed_ids 
                and not n.is_duplicate 
                and n.relevance_label in ["RELEVANT", "PARTIALLY_RELEVANT"]
            ]

            for i in range(0, len(to_extract), self.BATCH_SIZE):
                batch = to_extract[i:i + self.BATCH_SIZE]
                batch_payload = [
                    {
                        "source_platform": n.raw_evidence.source_platform if n.raw_evidence else "public_forum",
                        "category": n.raw_evidence.category if n.raw_evidence else "General",
                        "normalized_text": n.normalized_text
                    }
                    for n in batch
                ]
                
                beh_output = await self.llm.extract_behavior_batch(batch_payload)
                
                for item in beh_output.items:
                    if 0 <= item.record_index < len(batch):
                        norm_rec = batch[item.record_index]
                        analyzed_item = AnalyzedEvidence(
                            normalized_evidence_id=norm_rec.id,
                            dataset_id=dataset_id,
                            user_context=item.user_context,
                            shopping_category=item.shopping_category,
                            wishlist_intent=item.wishlist_intent,
                            desired_outcome=item.desired_outcome,
                            primary_barrier=item.primary_barrier,
                            barrier_category=item.barrier_category,
                            root_cause=item.root_cause,
                            remaining_uncertainty=item.remaining_uncertainty,
                            external_workaround=item.external_workaround,
                            journey_stage=item.journey_stage,
                            confidence=item.confidence,
                            evidence_limitations=item.evidence_limitations
                        )
                        self.db.add(analyzed_item)

                await self.db.flush()

            # 5. Finalize Dataset Statistics
            stmt_count = select(NormalizedEvidence).where(NormalizedEvidence.dataset_id == dataset_id)
            count_res = await self.db.execute(stmt_count)
            dataset_norms = count_res.scalars().all()
            
            relevant_count = sum(1 for n in dataset_norms if n.relevance_label in ["RELEVANT", "PARTIALLY_RELEVANT"] and not n.is_duplicate)
            
            dataset.processed_records = len(dataset_norms)
            dataset.relevant_records = relevant_count
            dataset.status = "COMPLETED"
            dataset.error_message = None
            
            await self.db.commit()
            await self.db.refresh(dataset)
            
            logger.info(f"Phase 2 pipeline completed for dataset '{dataset.id}': {dataset.processed_records} processed, {dataset.relevant_records} relevant.")
            return dataset

        except Exception as e:
            await self.db.rollback()
            logger.exception(f"Pipeline execution failed for dataset '{dataset_id}': {e}")
            
            # Record failure in dataset status
            dataset.status = "FAILED"
            dataset.error_message = str(e)
            await self.db.commit()
            raise
