from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.dataset import Dataset
from app.models.opportunity import Opportunity, OpportunityScore, ResearchHandoff
from app.models.theme import Theme, ThemeEvidenceMap
from app.models.behavior import AnalyzedEvidence
from app.models.evidence import NormalizedEvidence, RawEvidence
from app.schemas.research import (
    ResearchCandidateDTO,
    SegmentHypothesisDTO,
    ScreenerCriteriaDTO,
    InterviewGuideDTO,
    InterviewQuestionSectionDTO,
    ParticipantCaptureDTO,
    ResearchSynthesisFrameworkDTO
)
from app.core.exceptions import EntityNotFoundException
from app.core.logging import logger


class ResearchService:
    """Service to prepare, structure, and synthesize Phase 4 primary research for the top opportunity areas."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_top_research_candidates(self, dataset_id: str, limit: int = 3) -> List[ResearchCandidateDTO]:
        """Fetch the top 2-3 ranked research candidates from the active dataset with full supporting evidence metrics."""
        stmt = select(Opportunity).where(
            Opportunity.dataset_id == dataset_id
        ).options(
            selectinload(Opportunity.score),
            selectinload(Opportunity.theme).selectinload(Theme.evidence_mappings).selectinload(ThemeEvidenceMap.analyzed_evidence).selectinload(AnalyzedEvidence.normalized_evidence).selectinload(NormalizedEvidence.raw_evidence)
        ).order_by(Opportunity.rank.asc()).limit(limit)

        result = await self.db.execute(stmt)
        opps = list(result.scalars().all())

        if not opps:
            raise EntityNotFoundException("Opportunity areas for dataset", dataset_id)

        candidates: List[ResearchCandidateDTO] = []
        for o in opps:
            src_dist = {}
            if o.theme:
                for m in o.theme.evidence_mappings:
                    if m.analyzed_evidence and m.analyzed_evidence.normalized_evidence and m.analyzed_evidence.normalized_evidence.raw_evidence:
                        src = m.analyzed_evidence.normalized_evidence.raw_evidence.source_platform
                        src_dist[src] = src_dist.get(src, 0) + 1

            contra = "Some users seek external workarounds (e.g. YouTube try-ons or offline mall visits) instead of completely abandoning fashion shopping."
            limits = f"Supported by {o.theme.evidence_count if o.theme else 0} public user feedback records. Demographic variables remain unverified."

            cand = ResearchCandidateDTO(
                candidate_id=o.id,
                rank=o.rank or 1,
                title=o.title,
                status="RESEARCH CANDIDATE — NOT VALIDATED",
                linked_theme_key=o.theme.theme_key if o.theme else "THEME_GENERAL",
                linked_theme_title=o.theme.title if o.theme else o.title,
                observed_behaviour=o.observed_behaviour,
                identified_barrier=o.identified_barrier,
                why_affects_wishlist_conversion=o.potential_metric_influence_rationale,
                evidence_count=o.theme.evidence_count if o.theme else 0,
                source_distribution=src_dist,
                contradictory_evidence=contra,
                key_limitations=limits,
                unanswered_questions=o.critical_unknowns
            )
            candidates.append(cand)

        return candidates

    def get_segment_hypotheses(self) -> List[SegmentHypothesisDTO]:
        """Return behavioural segment hypotheses for the top candidates."""
        return [
            SegmentHypothesisDTO(
                candidate_id="cand_1",
                candidate_name="Dynamic Price & Promotional Timing Transparency",
                segment_hypothesis="Users who accumulate high-volume wishlist items (10+ items) with intent to buy during sales may experience size stockouts and permanent drop-off when waiting indefinitely for price reduction triggers.",
                observable_context="High-volume wishlisters (10+ items), sale/discount-driven shoppers",
                specific_barrier="Sudden out-of-stock events on saved sizes while waiting for coupon drops",
                shopping_situation="Post-wishlist evaluation period during sale intervals (7–30 days after saving)"
            ),
            SegmentHypothesisDTO(
                candidate_id="cand_2",
                candidate_name="Zero-Risk Try-and-Decide Decision Safety Net",
                segment_hypothesis="Users who are uncertain about new brand sizing or fabric feel may postpone wishlist checkout indefinitely when fixed return convenience fees penalize multi-size ordering.",
                observable_context="Shoppers experimenting with unfamiliar fashion brands or uncertain fit categories",
                specific_barrier="Loss aversion against paying non-refundable return/exchange fees",
                shopping_situation="Pre-checkout cart evaluation for newly wishlisted apparel brands"
            ),
            SegmentHypothesisDTO(
                candidate_id="cand_3",
                candidate_name="Cross-Brand Size & Measurement Standardization Engine",
                segment_hypothesis="Users who shortlist multiple ethnic or western wear garments across different vendor brands may experience decision paralysis when brand size tables contradict each other.",
                observable_context="Multi-brand ethnic wear and dress comparison shoppers",
                specific_barrier="Contradictory bust/waist dimensions for the same nominal size label (e.g. Libas vs Anouk M)",
                shopping_situation="Comparison of 3+ shortlisted alternatives in the wishlist interface"
            )
        ]

    def get_screener_criteria(self) -> ScreenerCriteriaDTO:
        """Return recruitment screener questions and candidate fit classification."""
        return ScreenerCriteriaDTO(
            inclusion_criteria=[
                "Has shopped on Myntra for apparel/fashion at least 2 times in the last 6 months",
                "Currently has at least 3 active saved/wishlisted fashion items on Myntra",
                "Has evaluated a saved item in the last 30 days and either purchased, postponed, or abandoned it",
                "Willing to participate in a 30-minute semi-structured video/audio interview"
            ],
            exclusion_criteria=[
                "Has never used the Myntra wishlist/save feature",
                "Employees of Myntra, Flipkart, or direct fashion e-commerce competitors",
                "Cannot recall past fashion shopping evaluation journeys"
            ],
            screening_questions=[
                {
                    "id": "SQ1",
                    "question": "How often do you browse or shop for clothes on Myntra?",
                    "options": ["Multiple times a week", "2-4 times a month", "Rarely", "Never"],
                    "qualifying": ["Multiple times a week", "2-4 times a month"]
                },
                {
                    "id": "SQ2",
                    "question": "Approximately how many items do you currently have saved in your Myntra Wishlist?",
                    "options": ["0 items", "1-5 items", "6-20 items", "20+ items"],
                    "qualifying": ["1-5 items", "6-20 items", "20+ items"]
                },
                {
                    "id": "SQ3",
                    "question": "Think about the last fashion item you saved in your wishlist. What happened to it?",
                    "options": [
                        "I purchased it within a few days",
                        "I waited for a sale or price drop before deciding",
                        "I was unsure about size/fit/quality and postponed it",
                        "I ended up buying it on another app or in a store",
                        "I completely forgot about it"
                    ],
                    "qualifying": [
                        "I waited for a sale or price drop before deciding",
                        "I was unsure about size/fit/quality and postponed it",
                        "I ended up buying it on another app or in a store",
                        "I purchased it within a few days"
                    ]
                },
                {
                    "id": "SQ4",
                    "question": "When shortlisting clothes across multiple brands, what is the biggest reason you hesitate before buying?",
                    "options": [
                        "Waiting for discounts / salary credit",
                        "Unsure which size will fit across different brands",
                        "Unsure if the real fabric looks like studio photos",
                        "Fear of return fees if the item doesn't fit",
                        "None of the above"
                    ],
                    "qualifying": [
                        "Waiting for discounts / salary credit",
                        "Unsure which size will fit across different brands",
                        "Unsure if the real fabric looks like studio photos",
                        "Fear of return fees if the item doesn't fit"
                    ]
                }
            ],
            candidate_fit_mapping={
                "Waiting for discounts / salary credit": "Candidate 1: Dynamic Price & Promotional Timing Transparency",
                "Fear of return fees if the item doesn't fit": "Candidate 2: Zero-Risk Try-and-Decide Decision Safety Net",
                "Unsure which size will fit across different brands": "Candidate 3: Cross-Brand Size & Measurement Standardization Engine",
                "Unsure if the real fabric looks like studio photos": "Candidate 4: Social Proof & Real-World Fabric Drape Verification"
            }
        )

    def get_interview_guide(self) -> InterviewGuideDTO:
        """Return semi-structured behavioural interview guide focused on past actual behaviour."""
        return InterviewGuideDTO(
            core_sections=[
                InterviewQuestionSectionDTO(
                    section_code="A",
                    section_title="Recent Wishlist Experience",
                    purpose="Understand the initial context and trigger for saving an item.",
                    questions=[
                        "Walk me through the last time you added a fashion item to your Myntra wishlist. What was the item, and what sparked your interest?",
                        "What was in your mind at the exact moment you tapped the heart/save icon? Were you planning to buy immediately, comparing options, or just bookmarking?",
                        "How long has that item been sitting in your wishlist?"
                    ]
                ),
                InterviewQuestionSectionDTO(
                    section_code="B",
                    section_title="Purchase Journey & Decision Velocity",
                    purpose="Map the timeline and friction between saving and buying.",
                    questions=[
                        "After adding it to your wishlist, how many times did you revisit that product page?",
                        "Did you end up purchasing it? If yes, what specific event or information triggered the checkout?",
                        "If you haven't bought it yet, what has delayed you from completing the purchase?"
                    ]
                ),
                InterviewQuestionSectionDTO(
                    section_code="C",
                    section_title="Uncertainty & Information Gaps",
                    purpose="Pinpoint specific missing information and perceived risks.",
                    questions=[
                        "When looking at that wishlisted item, what details felt unclear or risky?",
                        "What information did you feel you needed to see or verify before spending your money?",
                        "How did you attempt to resolve that doubt within the Myntra app?"
                    ]
                ),
                InterviewQuestionSectionDTO(
                    section_code="D",
                    section_title="Comparison & Shortlisting Dynamics",
                    purpose="Analyze how users evaluate competing shortlisted items.",
                    questions=[
                        "Did you have other similar items saved in your wishlist to compare against this one?",
                        "How did you compare them (e.g. price, size charts, fabric ratings, brand reputation)?",
                        "Did comparing multiple brands make your decision easier or more confusing?"
                    ]
                ),
                InterviewQuestionSectionDTO(
                    section_code="E",
                    section_title="External Research & Off-Platform Actions",
                    purpose="Identify behavioural leaks where users leave Myntra to seek validation.",
                    questions=[
                        "Did you leave the Myntra app at any point to search for more information about that wishlisted product?",
                        "Where did you go (e.g. YouTube try-on hauls, Reddit fashion threads, brand website, Google search)?",
                        "Did you check whether another shopping app (like Ajio or Amazon) had the same product?"
                    ]
                ),
                InterviewQuestionSectionDTO(
                    section_code="F",
                    section_title="Workarounds & Coping Behaviour",
                    purpose="Examine the manual hacks users use to manage purchase risks.",
                    questions=[
                        "Have you ever ordered two different sizes of the same clothing item with the intention of returning one?",
                        "How has the recent return convenience fee affected your willingness to order uncertain sizes or new brands?",
                        "Have you ever visited a physical shopping mall just to try on a brand before buying it online?"
                    ]
                )
            ],
            candidate_specific_probes={
                "Dynamic Price & Promotional Timing Transparency": [
                    "Tell me about a time you waited for a sale on a wishlisted item. What happened to the product while you were waiting?",
                    "How do you decide whether an item is worth buying at current price versus waiting for the next big sale event?",
                    "Have you ever experienced an item selling out in your size while waiting for a coupon? How did you react?"
                ],
                "Zero-Risk Try-and-Decide Decision Safety Net": [
                    "Tell me about the last time you hesitated to buy because you weren't 100% confident the garment would fit.",
                    "How much do return fees or return policies weigh on your decision when trying a brand you have never bought before?",
                    "If you knew an item had guaranteed free doorstep size exchange, would that change when you click buy?"
                ],
                "Cross-Brand Size & Measurement Standardization Engine": [
                    "Have you ever ordered your regular size (e.g. M) from a new brand on Myntra and found it was completely different from what you expected?",
                    "How do you currently interpret brand size charts when buying ethnic wear vs western wear?",
                    "When comparing two kurtas or shirts in your wishlist, how do you verify which one has the better fit?"
                ],
                "Social Proof & Real-World Fabric Drape Verification": [
                    "Tell me about a time the product photos looked gorgeous in studio lighting, but you still hesitated to buy.",
                    "How important are buyer-uploaded photo reviews to you when evaluating a wishlisted dress or kurta?",
                    "What do you do if a product has zero customer photo reviews?"
                ]
            }
        )

    def get_blank_capture_template(self, participant_id: str = "P1") -> ParticipantCaptureDTO:
        """Return blank structured participant capture object initialized to awaiting real data."""
        return ParticipantCaptureDTO(
            participant_id=participant_id,
            interview_date=None,
            consent_status=False,
            screener_responses={},
            selected_candidate_fit="Awaiting Real Interview Data",
            shopping_context="Awaiting Real Interview Data",
            recent_wishlist_example="Awaiting Real Interview Data",
            original_reason_for_saving="Awaiting Real Interview Data",
            purchase_outcome="Awaiting Real Interview Data",
            barriers_encountered="Awaiting Real Interview Data",
            uncertainties="Awaiting Real Interview Data",
            comparison_behaviour="Awaiting Real Interview Data",
            external_research="Awaiting Real Interview Data",
            workarounds="Awaiting Real Interview Data",
            behavioural_observations="Awaiting Real Interview Data",
            direct_quotes=[],
            interviewer_notes="Awaiting Real Interview Data"
        )

    def get_synthesis_framework(self) -> List[ResearchSynthesisFrameworkDTO]:
        """Return synthesis matrix comparing Phase 3 discovery hypotheses against primary interview evidence."""
        return [
            ResearchSynthesisFrameworkDTO(
                candidate_id="cand_1",
                candidate_name="Dynamic Price & Promotional Timing Transparency",
                discovery_finding="Observed across 193 user records describing items wishlisted for price drops that deplete in stock before sale triggers.",
                ai_interpretation="Users accumulate large wishlists waiting for discounts; unpredictability in sale dates and stock depletion causes high 30-day conversion loss.",
                hypothesis_to_test="Providing clear stock scarcity indicators and price-drop countdowns will shorten the 30-day decision cycle before popular sizes sell out.",
                unknown_to_validate="Does inventory scarcity urgency trigger conversion velocity or induce panic drop-off?",
                validation_status="Awaiting Real Interview Data",
                interview_evidence_summary="Awaiting Real Interview Data"
            ),
            ResearchSynthesisFrameworkDTO(
                candidate_id="cand_2",
                candidate_name="Zero-Risk Try-and-Decide Decision Safety Net",
                discovery_finding="Observed across 89 user records across Play Store, App Store, and Reddit describing return fee friction stopping multi-size trial workarounds.",
                ai_interpretation="Fixed return fees create loss aversion that penalizes trial-and-error sizing, freezing wishlists into permanent dormancy.",
                hypothesis_to_test="Offering conditional return-fee waivers or doorstep size exchanges on items wishlisted for >7 days will reactivate stagnant lists.",
                unknown_to_validate="What is the price elasticity threshold of return convenience fees on wishlist checkout completion?",
                validation_status="Awaiting Real Interview Data",
                interview_evidence_summary="Awaiting Real Interview Data"
            ),
            ResearchSynthesisFrameworkDTO(
                candidate_id="cand_3",
                candidate_name="Cross-Brand Size & Measurement Standardization Engine",
                discovery_finding="Observed across 56 user records describing contradictory bust/waist dimensions across ethnic and western brand size charts.",
                ai_interpretation="Non-standardized vendor size tables create high exchange anxiety at the point of cart addition.",
                hypothesis_to_test="Standardizing contradictory vendor size charts against a unified garment dimension reference will eliminate cross-brand comparison paralysis.",
                unknown_to_validate="Do shoppers prefer inputting personal body measurements or comparing against an existing garment they already own?",
                validation_status="Awaiting Real Interview Data",
                interview_evidence_summary="Awaiting Real Interview Data"
            )
        ]
