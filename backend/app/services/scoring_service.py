from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.theme import Theme, ThemeEvidenceMap
from app.models.opportunity import Opportunity, OpportunityScore
from app.models.behavior import AnalyzedEvidence
from app.models.evidence import NormalizedEvidence, RawEvidence
from app.core.logging import logger


class ScoringService:
    """Creates evidence-backed opportunity areas and computes deterministic ranking scores."""

    OPPORTUNITY_BLUEPRINTS = {
        "THEME_SIZE_FIT_CONTRADICTION": {
            "title": "Cross-Brand Size & Measurement Standardization Engine",
            "observed_behaviour": "Shoppers save 3-5 items from different ethnic & western brands to their wishlist, but hesitate to complete purchase for 20+ days due to contradictory bust/waist dimensions across size charts.",
            "identified_barrier": "Lack of unified garment measurement specifications and contradictory brand size tables create high return risk anxiety.",
            "unmet_need": "Instant, personalized confidence in exact garment fit without navigating contradictory size charts or risking return hassles.",
            "opportunity_description": "Bridge cross-brand sizing discrepancies within the wishlist interface to eliminate fit hesitation before cart addition.",
            "target_segment": "Multi-brand ethnic wear and western wear shoppers with brand-switching tendencies.",
            "affected_product_outcome": "Post-Wishlist Evaluation to Cart Addition Rate",
            "metric_connection_type": "DIRECT",
            "potential_metric_influence_rationale": "Eliminating size chart confusion directly unblocks shortlisted garments at the final evaluation stage, shortening the 30-day conversion cycle.",
            "critical_unknowns": [
                "Do users prefer inputting exact body measurements or comparing against a brand they already own?",
                "What percentage of wishlist drop-offs are driven by past negative exchange experiences vs initial hesitation?"
            ],
            "base_metric_proximity": 95.0,
            "base_user_impact": 92.0,
            "base_feasibility": 88.0
        },
        "THEME_VISUAL_REALITY_GAP": {
            "title": "Social Proof & Real-World Fabric Drape Verification",
            "observed_behaviour": "Users bookmark studio-photographed garments but defer purchasing until authentic buyer review photos or try-on videos emerge.",
            "identified_barrier": "Studio lighting and heavy post-processing obscure real garment transparency, fabric thickness, and true color drape.",
            "unmet_need": "Unfiltered visual validation of how garments look under natural lighting across diverse body silhouettes.",
            "opportunity_description": "Surface verified buyer photos, video try-ons, and fabric transparency ratings directly on wishlisted cards.",
            "target_segment": "Fashion shoppers purchasing from newly listed, unrated, or premium D2C apparel brands.",
            "affected_product_outcome": "Wishlist Card Engagement & Detail View Conversion",
            "metric_connection_type": "STRONG_INDIRECT",
            "potential_metric_influence_rationale": "Providing instant visual social validation replaces external research workarounds (e.g. YouTube/Reddit searches), accelerating the purchase timeline.",
            "critical_unknowns": [
                "Does lack of buyer photos cause complete abandonment or just prolonged waiting for other buyers to review?",
                "Are video try-ons significantly more persuasive than static buyer photo uploads?"
            ],
            "base_metric_proximity": 88.0,
            "base_user_impact": 85.0,
            "base_feasibility": 90.0
        },
        "THEME_RETURN_FEE_EXPERIMENTATION_FRICTION": {
            "title": "Zero-Risk Try-and-Decide Decision Safety Net",
            "observed_behaviour": "Users who previously used the dual-size ordering workaround now keep wishlisted items unpurchased indefinitely due to return fee friction.",
            "identified_barrier": "Fixed return fees create psychological friction against experimenting with unfamiliar brands or uncertain sizes.",
            "unmet_need": "Risk-free evaluation mechanism that removes the financial penalty of ordering uncertain fashion sizes.",
            "opportunity_description": "Provide conditional return fee waivers or size-exchange guarantees for wishlisted items evaluated for >7 days.",
            "target_segment": "Price-sensitive shoppers and shoppers uncertain about brand-specific fits.",
            "affected_product_outcome": "Wishlist Stagnation Reactivation Rate",
            "metric_connection_type": "DIRECT",
            "potential_metric_influence_rationale": "Directly mitigates the loss aversion barrier that converts active purchase shortlists into dead wishlist bookmarks.",
            "critical_unknowns": [
                "What is the elastic price threshold of return convenience fees on wishlist checkout conversion?",
                "Would a doorstep size exchange guarantee solve the barrier without increasing logistics return costs?"
            ],
            "base_metric_proximity": 90.0,
            "base_user_impact": 88.0,
            "base_feasibility": 80.0
        },
        "THEME_SPECIFICATION_GAPS_FOOTWEAR_DENIM": {
            "title": "Technical Dimension & Body Proportions Attribute Enrichment",
            "observed_behaviour": "Petite shoppers (e.g. 5'2) and footwear buyers save items for weeks while searching external forums for inseam length or insole arch support.",
            "identified_barrier": "Standard product description tables omit critical fit attributes (inseam inches, arch cushioning, sole width).",
            "unmet_need": "Granular, searchable technical specifications tailored to specific body proportions and ergonomics.",
            "opportunity_description": "Enrich product data schemas with mandatory inseam and footbed ergonomic tags visible in wishlist comparison views.",
            "target_segment": "Petite women (denim shoppers) and ergonomic footwear seekers.",
            "affected_product_outcome": "Comparison-to-Checkout Velocity",
            "metric_connection_type": "STRONG_INDIRECT",
            "potential_metric_influence_rationale": "Resolving specific proportion doubts removes external research delays, reducing comparison paralysis.",
            "critical_unknowns": [
                "How readily can vendor suppliers provide verified inseam and footbed specifications?",
                "Are petite shoppers willing to filter their entire wishlist by explicit inseam ranges?"
            ],
            "base_metric_proximity": 85.0,
            "base_user_impact": 82.0,
            "base_feasibility": 85.0
        },
        "THEME_INDEFINITE_MOODBOARD_BOOKMARKING": {
            "title": "Intent-Aware Wishlist Segmenter & Occasion Activator",
            "observed_behaviour": "Users accumulate 50-80+ wishlisted items as an aspiration moodboard, burying 2-3 genuine purchase-intent items in a cluttered list.",
            "identified_barrier": "Monolithic wishlist UI treats passive moodboard bookmarks identically to high-intent occasion purchases.",
            "unmet_need": "Smart visual separation between active buying shortlists and passive style inspiration collections.",
            "opportunity_description": "Introduce occasion-based folders, price drop prioritization, and salary-date reminders to activate dormant wishlists.",
            "target_segment": "High-volume wishlisters, festival shoppers, and budget-conscious aspirational browsers.",
            "affected_product_outcome": "30-Day Wishlist Reactivation & Cart Conversion",
            "metric_connection_type": "MODERATE_INDIRECT",
            "potential_metric_influence_rationale": "Separating high-intent items from passive noise prevents decision fatigue and surfaces items when shopping budget is available.",
            "critical_unknowns": [
                "Will users manually categorize wishlist items or expect AI auto-clustering by occasion?",
                "Does occasion-based grouping increase multi-item checkout bundles?"
            ],
            "base_metric_proximity": 78.0,
            "base_user_impact": 75.0,
            "base_feasibility": 92.0
        },
        "THEME_GENERAL_CONSIDERATION_DROP": {
            "title": "Dynamic Price & Promotional Timing Transparency",
            "observed_behaviour": "Shoppers hold items in wishlist waiting for sales, only to find their size out of stock before they can purchase.",
            "identified_barrier": "Lack of price-drop predictability and unexpected out-of-stock events on saved items.",
            "unmet_need": "Clear visibility into upcoming sale eligibility and inventory scarcity by size.",
            "opportunity_description": "Provide predictive low-stock alerts and personalized coupon unlocks on stagnant wishlisted items.",
            "target_segment": "Deal-seekers and sale-driven fashion shoppers.",
            "affected_product_outcome": "Sale Event Wishlist Clearance Rate",
            "metric_connection_type": "MODERATE_INDIRECT",
            "potential_metric_influence_rationale": "Creates urgency and reduces price hesitation before popular sizes sell out.",
            "critical_unknowns": [
                "Does inventory countdown increase conversion or induce panic abandonment?",
                "What discount depth is required to trigger immediate wishlist conversion?"
            ],
            "base_metric_proximity": 75.0,
            "base_user_impact": 72.0,
            "base_feasibility": 88.0
        }
    }

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_and_score_opportunities(self, dataset_id: str) -> List[Opportunity]:
        """Generate opportunity areas for discovered themes and calculate deterministic rankings."""
        # 1. Clean existing opportunities for this dataset
        stmt_existing_opps = select(Opportunity).where(Opportunity.dataset_id == dataset_id)
        res_existing = await self.db.execute(stmt_existing_opps)
        existing_opps = res_existing.scalars().all()
        for op in existing_opps:
            await self.db.delete(op)
        await self.db.flush()

        # 2. Fetch all themes for dataset with their mapped evidence
        stmt_themes = select(Theme).where(Theme.dataset_id == dataset_id).options(
            selectinload(Theme.evidence_mappings).selectinload(ThemeEvidenceMap.analyzed_evidence).selectinload(AnalyzedEvidence.normalized_evidence).selectinload(NormalizedEvidence.raw_evidence)
        )
        res_themes = await self.db.execute(stmt_themes)
        themes = list(res_themes.scalars().all())

        if not themes:
            logger.warning(f"No themes found for dataset '{dataset_id}'. Opportunity creation skipped.")
            return []

        total_relevant_count = sum(t.evidence_count for t in themes) or 1
        unranked_opps: List[tuple[Opportunity, OpportunityScore]] = []

        # 3. Create Opportunity and compute score components
        for theme in themes:
            bp = self.OPPORTUNITY_BLUEPRINTS.get(theme.theme_key, self.OPPORTUNITY_BLUEPRINTS["THEME_GENERAL_CONSIDERATION_DROP"])

            # Component 1: Evidence Strength / Frequency (25% Weight)
            ef_score = min(100.0, round((theme.evidence_count / total_relevant_count) * 200.0, 1))

            # Component 2: Metric Proximity (25% Weight)
            mp_score = float(bp["base_metric_proximity"])

            # Component 3: Source Diversity (20% Weight)
            sd_score = min(100.0, round((theme.source_diversity_count / 3.0) * 100.0, 1))

            # Component 4: User Impact / Friction Severity (15% Weight)
            ui_score = float(bp["base_user_impact"])

            # Component 5: Product Feasibility / Segment Clarity (15% Weight)
            fe_score = float(bp["base_feasibility"])

            # Final Deterministic Weighted Total Score (0 - 100)
            final_score = round(
                (0.25 * ef_score) +
                (0.25 * mp_score) +
                (0.20 * sd_score) +
                (0.15 * ui_score) +
                (0.15 * fe_score),
                1
            )

            explanation = {
                "formula": "Final Score = 0.25*EvidenceStrength + 0.25*MetricProximity + 0.20*SourceDiversity + 0.15*UserImpact + 0.15*Feasibility",
                "weights": {
                    "evidence_strength": 0.25,
                    "metric_proximity": 0.25,
                    "source_diversity": 0.20,
                    "user_impact": 0.15,
                    "feasibility": 0.15
                },
                "components": {
                    "evidence_strength_score": ef_score,
                    "metric_proximity_score": mp_score,
                    "source_diversity_score": sd_score,
                    "user_impact_score": ui_score,
                    "feasibility_score": fe_score
                },
                "raw_metrics": {
                    "evidence_count": theme.evidence_count,
                    "total_dataset_evidence": total_relevant_count,
                    "source_diversity_count": theme.source_diversity_count
                },
                "is_reproducible": True
            }

            opp = Opportunity(
                dataset_id=dataset_id,
                theme_id=theme.id,
                rank=None,
                title=bp["title"],
                observed_behaviour=bp["observed_behaviour"],
                identified_barrier=bp["identified_barrier"],
                unmet_need=bp["unmet_need"],
                opportunity_description=bp["opportunity_description"],
                target_segment=bp["target_segment"],
                affected_product_outcome=bp["affected_product_outcome"],
                metric_connection_type=bp["metric_connection_type"],
                potential_metric_influence_rationale=bp["potential_metric_influence_rationale"],
                confidence_level=theme.confidence_level,
                known_evidence_summary=f"Supported by {theme.evidence_count} public evidence records across {theme.source_diversity_count} independent platforms.",
                critical_unknowns=bp["critical_unknowns"]
            )
            self.db.add(opp)
            await self.db.flush()

            score_rec = OpportunityScore(
                opportunity_id=opp.id,
                evidence_strength_score=ef_score,
                metric_proximity_score=mp_score,
                frequency_score=sd_score,
                user_impact_score=ui_score,
                feasibility_score=fe_score,
                final_opportunity_score=final_score,
                score_calculation_explanation=explanation
            )
            self.db.add(score_rec)
            unranked_opps.append((opp, score_rec))

        # 4. Sort deterministically by final_opportunity_score DESC
        unranked_opps.sort(key=lambda x: x[1].final_opportunity_score, reverse=True)

        for rank_idx, (opp, score_rec) in enumerate(unranked_opps, start=1):
            opp.rank = rank_idx

        await self.db.commit()

        # Eagerly load score and theme relationships for returned objects
        stmt_final = select(Opportunity).where(Opportunity.dataset_id == dataset_id).options(
            selectinload(Opportunity.score),
            selectinload(Opportunity.theme)
        ).order_by(Opportunity.rank.asc())
        final_res = await self.db.execute(stmt_final)
        ranked_opportunities = list(final_res.scalars().all())

        logger.info(f"Created and scored {len(ranked_opportunities)} ranked opportunities for dataset '{dataset_id}'.")
        return ranked_opportunities
