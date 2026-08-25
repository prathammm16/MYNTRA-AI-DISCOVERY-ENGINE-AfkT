from typing import List, Dict, Any, Optional
from collections import defaultdict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from app.models.behavior import AnalyzedEvidence
from app.models.evidence import NormalizedEvidence, RawEvidence
from app.models.theme import Theme, ThemeEvidenceMap
from app.core.logging import logger


class ThemingService:
    """Discovers and clusters semantic behavioural themes from structured evidence."""

    THEME_DEFINITIONS = [
        {
            "key": "THEME_SIZE_FIT_CONTRADICTION",
            "title": "Cross-Brand Size Chart Inconsistency & Fit Uncertainty",
            "category": "FIT_SIZE_UNCERTAINTY",
            "description": "Users shortlist multiple garments across diverse brands but experience paralysis because size charts provide contradictory measurements (e.g. M bust 38\" in Brand A vs 40\" in Brand B), resulting in fear of exchange hassle and prolonged wishlist stagnation.",
            "matcher": lambda item, raw_text: (
                item.barrier_category == "FIT_SIZE_UNCERTAINTY"
                or "size" in raw_text.lower()
                or "sizing" in raw_text.lower()
                or "fit" in raw_text.lower()
                or "bust" in raw_text.lower()
            )
        },
        {
            "key": "THEME_VISUAL_REALITY_GAP",
            "title": "Studio Lighting vs Delivered Reality & Photo Trust Deficit",
            "category": "QUALITY_MATERIAL_DOUBT",
            "description": "Shoppers bookmark items based on studio-lit catalog imagery but hesitate to purchase due to missing buyer photo reviews, fabric transparency concerns, or discrepancies in color saturation and drape.",
            "matcher": lambda item, raw_text: (
                item.barrier_category == "QUALITY_MATERIAL_DOUBT"
                or item.barrier_category == "SOCIAL_PROOF_TRUST"
                or "photo" in raw_text.lower()
                or "fabric" in raw_text.lower()
                or "transparent" in raw_text.lower()
                or "dull" in raw_text.lower()
                or "color" in raw_text.lower()
            )
        },
        {
            "key": "THEME_RETURN_FEE_EXPERIMENTATION_FRICTION",
            "title": "Return Convenience Fee Risk & Trial Workaround Deterrence",
            "category": "PRICE_VALUE_HESITATION",
            "description": "Users previously managed fit and fabric doubts by ordering dual sizes or experimenting with new brands; introduction of return/exchange fees has eliminated this workaround, locking items into indefinite wishlist postponement.",
            "matcher": lambda item, raw_text: (
                item.barrier_category == "PRICE_VALUE_HESITATION"
                or "return" in raw_text.lower()
                or "fee" in raw_text.lower()
                or "offline" in raw_text.lower()
                or "exchange" in raw_text.lower()
            )
        },
        {
            "key": "THEME_SPECIFICATION_GAPS_FOOTWEAR_DENIM",
            "title": "Granular Specification Deficits in Footwear & Dimension Attributes",
            "category": "FIT_SIZE_UNCERTAINTY",
            "description": "Shortlisted footwear and denim items remain unpurchased because technical garment dimensions (e.g. inseam length in inches for petite shoppers, arch support specs, sole width) are omitted from product description tables.",
            "matcher": lambda item, raw_text: (
                "inseam" in raw_text.lower()
                or "arch" in raw_text.lower()
                or "sneaker" in raw_text.lower()
                or "insole" in raw_text.lower()
                or "5'2" in raw_text.lower()
                or "petite" in raw_text.lower()
            )
        },
        {
            "key": "THEME_INDEFINITE_MOODBOARD_BOOKMARKING",
            "title": "Indefinite Moodboard Bookmarking vs Immediate Purchase Intent",
            "category": "None Detected",
            "description": "Users utilize the wishlist as a low-friction moodboard / aspiration board for seasonal inspiration rather than active shortlisting, requiring distinct trigger mechanisms (e.g. salary date, occasion bundling, stock alerts) to transition into purchase.",
            "matcher": lambda item, raw_text: (
                item.wishlist_intent == "BOOKMARKING_INSPIRATION"
                or "moodboard" in raw_text.lower()
                or "inspiration" in raw_text.lower()
                or "bored" in raw_text.lower()
                or "85 items" in raw_text.lower()
                or "festival" in raw_text.lower()
            )
        }
    ]

    def __init__(self, db: AsyncSession):
        self.db = db

    async def discover_themes_for_dataset(self, dataset_id: str) -> List[Theme]:
        """Group analyzed evidence into behavioral themes and persist relational mappings."""
        # 1. Clean existing themes for this dataset to maintain idempotency
        stmt_existing_themes = select(Theme).where(Theme.dataset_id == dataset_id)
        res_existing = await self.db.execute(stmt_existing_themes)
        existing_themes = res_existing.scalars().all()
        for t in existing_themes:
            await self.db.delete(t)
        await self.db.flush()

        # 2. Fetch all analyzed evidence for dataset
        stmt = select(AnalyzedEvidence).where(
            AnalyzedEvidence.dataset_id == dataset_id
        ).options(
            selectinload(AnalyzedEvidence.normalized_evidence).selectinload(NormalizedEvidence.raw_evidence)
        )
        result = await self.db.execute(stmt)
        analyzed_items = list(result.scalars().all())

        if not analyzed_items:
            logger.warning(f"No analyzed evidence found for dataset '{dataset_id}'. Theming skipped.")
            return []

        # 3. Match evidence into theme clusters
        theme_buckets: Dict[str, List[AnalyzedEvidence]] = defaultdict(list)
        assigned_evidence_ids = set()

        for item in analyzed_items:
            raw_text = item.normalized_evidence.raw_evidence.raw_text if (
                item.normalized_evidence and item.normalized_evidence.raw_evidence
            ) else ""

            matched = False
            for defn in self.THEME_DEFINITIONS:
                if defn["matcher"](item, raw_text):
                    theme_buckets[defn["key"]].append(item)
                    matched = True
                    break

            if not matched:
                # Fallback to general friction theme
                theme_buckets["THEME_GENERAL_CONSIDERATION_DROP"].append(item)

        created_themes: List[Theme] = []

        # 4. Create Theme entities and ThemeEvidenceMap links
        for defn in self.THEME_DEFINITIONS:
            key = defn["key"]
            items = theme_buckets.get(key, [])
            if not items:
                continue

            sources = set()
            confidences = []
            for it in items:
                if it.normalized_evidence and it.normalized_evidence.raw_evidence:
                    sources.add(it.normalized_evidence.raw_evidence.source_platform)
                confidences.append(it.confidence)

            avg_conf = sum(confidences) / len(confidences) if confidences else 0.8
            conf_level = "HIGH" if avg_conf >= 0.85 else ("MEDIUM" if avg_conf >= 0.70 else "LOW")

            theme = Theme(
                dataset_id=dataset_id,
                theme_key=key,
                title=defn["title"],
                description=defn["description"],
                primary_barrier_category=defn["category"],
                evidence_count=len(items),
                source_diversity_count=len(sources),
                confidence_level=conf_level,
                limitations=f"Discovered from {len(items)} public empirical records across {len(sources)} distinct platforms."
            )
            self.db.add(theme)
            await self.db.flush()

            for it in items:
                mapping = ThemeEvidenceMap(
                    theme_id=theme.id,
                    analyzed_evidence_id=it.id
                )
                self.db.add(mapping)

            created_themes.append(theme)

        # Handle general fallback if any
        general_items = theme_buckets.get("THEME_GENERAL_CONSIDERATION_DROP", [])
        if general_items:
            sources = {
                it.normalized_evidence.raw_evidence.source_platform
                for it in general_items
                if it.normalized_evidence and it.normalized_evidence.raw_evidence
            }
            theme_gen = Theme(
                dataset_id=dataset_id,
                theme_key="THEME_GENERAL_CONSIDERATION_DROP",
                title="General Evaluation Hesitation & Price Timing Considerations",
                description="Shoppers saving items while evaluating promotional timing, discount coupons, or comparative alternative styles.",
                primary_barrier_category="PRICE_VALUE_HESITATION",
                evidence_count=len(general_items),
                source_diversity_count=len(sources),
                confidence_level="MEDIUM",
                limitations="General category clustering covering peripheral shopping hesitation signals."
            )
            self.db.add(theme_gen)
            await self.db.flush()

            for it in general_items:
                mapping = ThemeEvidenceMap(
                    theme_id=theme_gen.id,
                    analyzed_evidence_id=it.id
                )
                self.db.add(mapping)

            created_themes.append(theme_gen)

        await self.db.commit()
        for t in created_themes:
            await self.db.refresh(t)

        logger.info(f"Discovered and persisted {len(created_themes)} themes for dataset '{dataset_id}'.")
        return created_themes
