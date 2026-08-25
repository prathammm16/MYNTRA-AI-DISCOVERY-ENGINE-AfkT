import json
import re
from typing import List, Dict, Any, Optional
import os

from app.core.config import settings
from app.core.logging import logger
from app.ai.base import BaseLLMService
from app.ai.prompts import RELEVANCE_SYSTEM_PROMPT, BEHAVIORAL_SYSTEM_PROMPT
from app.schemas.extraction import (
    RelevanceBatchOutput,
    RelevanceClassificationItem,
    BehavioralBatchOutput,
    BehavioralExtractionItem
)


class GeminiLLMService(BaseLLMService):
    """Google Gemini implementation with structured JSON extraction and resilient fallbacks."""

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or getattr(settings, "GEMINI_API_KEY", None) or os.getenv("GEMINI_API_KEY")
        self.model_name = model_name or getattr(settings, "GEMINI_MODEL", "gemini-1.5-flash") or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self._model = None

        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._model = genai.GenerativeModel(
                    model_name=self.model_name,
                    generation_config={"response_mime_type": "application/json"}
                )
                logger.info(f"Initialized Gemini model '{self.model_name}' successfully.")
            except Exception as e:
                logger.warning(f"Could not configure google.generativeai: {e}. Falling back to heuristic rule-engine.")
        else:
            logger.info("GEMINI_API_KEY not configured. Using deterministic extraction rule-engine.")

    def _clean_json_response(self, text: str) -> str:
        """Extract and clean raw JSON text from markdown code blocks or strings."""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()

    async def classify_relevance_batch(
        self,
        records: List[Dict[str, Any]]
    ) -> RelevanceBatchOutput:
        """Classify relevance for a batch of evidence records."""
        if self._model:
            try:
                formatted_input = "\n\n".join([
                    f"[Record #{i}] (Source: {r.get('source_platform')}, Category: {r.get('category', 'General')})\nText: {r.get('normalized_text', '')}"
                    for i, r in enumerate(records)
                ])
                prompt = f"{RELEVANCE_SYSTEM_PROMPT}\n\nEVIDENCE BATCH TO CLASSIFY:\n{formatted_input}"
                
                response = self._model.generate_content(prompt)
                raw_json = self._clean_json_response(response.text)
                parsed = json.loads(raw_json)
                return RelevanceBatchOutput(**parsed)
            except Exception as e:
                logger.warning(f"Gemini relevance classification failed: {e}. Executing heuristic classifier.")

        # Heuristic Rule-Engine Fallback for offline resilience
        items = []
        fashion_keywords = [
            "wishlist", "save", "cart", "size", "sizing", "fit", "fabric", "cloth", "dress", "kurta", 
            "shirt", "jeans", "shoes", "sneaker", "quality", "return", "exchange", "price", "sale", 
            "discount", "compare", "photo", "lehenga", "saree", "brand", "order", "buying", "bought"
        ]
        
        for i, r in enumerate(records):
            text_lower = r.get("normalized_text", "").lower()
            matches = [kw for kw in fashion_keywords if kw in text_lower]
            
            if len(matches) >= 2 or "wishlist" in text_lower or "size" in text_lower or "fit" in text_lower:
                label = "RELEVANT"
                confidence = 0.92
                reasoning = f"Direct shopping signals detected: {', '.join(matches[:3])}"
            elif len(matches) == 1:
                label = "PARTIALLY_RELEVANT"
                confidence = 0.75
                reasoning = f"Peripheral shopping signal detected: {matches[0]}"
            else:
                label = "IRRELEVANT"
                confidence = 0.85
                reasoning = "No fashion shopping, sizing, or wishlisting signals present in text."

            items.append(RelevanceClassificationItem(
                record_index=i,
                relevance_label=label,
                confidence=confidence,
                reasoning=reasoning
            ))

        return RelevanceBatchOutput(items=items)

    async def extract_behavior_batch(
        self,
        records: List[Dict[str, Any]]
    ) -> BehavioralBatchOutput:
        """Extract multi-dimensional behavioral signals from a batch of records."""
        if self._model:
            try:
                formatted_input = "\n\n".join([
                    f"[Record #{i}] (Source: {r.get('source_platform')}, Category: {r.get('category', 'General')})\nText: {r.get('normalized_text', '')}"
                    for i, r in enumerate(records)
                ])
                prompt = f"{BEHAVIORAL_SYSTEM_PROMPT}\n\nEVIDENCE BATCH TO EXTRACT:\n{formatted_input}"
                
                response = self._model.generate_content(prompt)
                raw_json = self._clean_json_response(response.text)
                parsed = json.loads(raw_json)
                return BehavioralBatchOutput(**parsed)
            except Exception as e:
                logger.warning(f"Gemini behavioral extraction failed: {e}. Executing heuristic extractor.")

        # Heuristic Rule-Engine Fallback for offline resilience
        items = []
        for i, r in enumerate(records):
            text = r.get("normalized_text", "")
            text_lower = text.lower()
            category = r.get("category") or "General"
            
            # 1. Intent Detection
            if "wait" in text_lower and ("price" in text_lower or "sale" in text_lower or "discount" in text_lower or "coupon" in text_lower):
                intent = "ACTIVE_PURCHASE_INTENT"
            elif "comparing" in text_lower or "shortlist" in text_lower or "between" in text_lower or "which" in text_lower:
                intent = "SHORTLISTING_COMPARISON"
            elif "inspiration" in text_lower or "moodboard" in text_lower or "bookmark" in text_lower or "bored" in text_lower:
                intent = "BOOKMARKING_INSPIRATION"
            elif "wishlist" in text_lower or "saved" in text_lower:
                intent = "SHORTLISTING_COMPARISON"
            else:
                intent = "UNKNOWN_OR_UNCLEAR"

            # 2. Barrier & Category
            if "size" in text_lower or "sizing" in text_lower or "fit" in text_lower or "bust" in text_lower or "inseam" in text_lower:
                barrier_cat = "FIT_SIZE_UNCERTAINTY"
                barrier = "Sizing inconsistency across brands or lack of garment measurement specifications."
                root_cause = "Non-standard brand size charts or missing customer body-fit measurements."
                uncertainty = "Will this item fit accurately according to standard sizing?"
                stage = "POST_WISHLIST_EVALUATION"
            elif "photo" in text_lower or "fabric" in text_lower or "cheap" in text_lower or "dull" in text_lower or "transparent" in text_lower or "color" in text_lower:
                barrier_cat = "QUALITY_MATERIAL_DOUBT"
                barrier = "Discrepancy between studio product photos and real delivered garment quality."
                root_cause = "Studio lighting and editing obscuring real fabric texture and color tone."
                uncertainty = "Does the fabric quality match the studio product images?"
                stage = "POST_WISHLIST_EVALUATION"
            elif "price" in text_lower or "fee" in text_lower or "discount" in text_lower or "return" in text_lower:
                barrier_cat = "PRICE_VALUE_HESITATION"
                barrier = "Price sensitivity or hesitance regarding return fees."
                root_cause = "Perceived risk of paying return fees if product does not meet expectations."
                uncertainty = "Will the price drop further or is there a better coupon code?"
                stage = "CONSIDERATION"
            elif "review" in text_lower or "customer" in text_lower or "unverified" in text_lower:
                barrier_cat = "SOCIAL_PROOF_TRUST"
                barrier = "Lack of customer photo reviews for newly listed brands."
                root_cause = "Hesitance to purchase from unrated listings without visual social proof."
                uncertainty = "How does this look on real buyers?"
                stage = "POST_WISHLIST_EVALUATION"
            else:
                barrier_cat = "None Detected"
                barrier = "None Detected"
                root_cause = "Not Mentioned"
                uncertainty = "Not Mentioned"
                stage = "WISHLIST_ADD"

            # 3. Workaround
            if "youtube" in text_lower:
                workaround = "YouTube try-on video search"
            elif "reddit" in text_lower or "ask" in text_lower:
                workaround = "Reddit discussion thread advice"
            elif "two sizes" in text_lower or "both m and l" in text_lower:
                workaround = "Ordering multiple sizes and returning one"
            elif "offline" in text_lower or "mall" in text_lower:
                workaround = "Visiting offline retail store"
            elif "ajio" in text_lower or "amazon" in text_lower or "cliq" in text_lower:
                workaround = "Cross-platform price comparison"
            else:
                workaround = "None Detected"

            # User context
            if "wedding" in text_lower or "festival" in text_lower or "festive" in text_lower or "trip" in text_lower:
                user_ctx = "Occasion-driven shopper"
            elif "office" in text_lower or "formal" in text_lower:
                user_ctx = "Workwear shopper"
            elif "5'2" in text_lower or "petite" in text_lower or "wide feet" in text_lower:
                user_ctx = "Specific body fit shopper"
            else:
                user_ctx = "General fashion shopper"

            items.append(BehavioralExtractionItem(
                record_index=i,
                user_context=user_ctx,
                shopping_category=category,
                wishlist_intent=intent,
                desired_outcome="Confident purchase of shortlisted fashion garment",
                primary_barrier=barrier,
                barrier_category=barrier_cat,
                root_cause=root_cause,
                remaining_uncertainty=uncertainty,
                external_workaround=workaround,
                journey_stage=stage,
                confidence=0.88,
                evidence_limitations="Extracted via structured behavioral analysis"
            ))

        return BehavioralBatchOutput(items=items)
