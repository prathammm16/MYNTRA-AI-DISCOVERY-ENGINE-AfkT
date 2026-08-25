import pytest
from app.ai.gemini_service import GeminiLLMService


@pytest.mark.asyncio
async def test_relevance_classification():
    service = GeminiLLMService()
    batch = [
        {"normalized_text": "Wishlisted 3 dresses for my sister's wedding but size charts are confusing.", "source_platform": "reddit"},
        {"normalized_text": "Stock market went up by 500 points today.", "source_platform": "reddit"}
    ]
    output = await service.classify_relevance_batch(batch)
    assert len(output.items) == 2
    assert output.items[0].relevance_label in ["RELEVANT", "PARTIALLY_RELEVANT"]
    assert output.items[1].relevance_label == "IRRELEVANT"


@pytest.mark.asyncio
async def test_behavioral_multi_field_extraction():
    service = GeminiLLMService()
    batch = [
        {
            "normalized_text": "Comparing two sneakers in my wishlist for casual wear. Looked up YouTube try-ons because arch support is unclear.",
            "source_platform": "reddit",
            "category": "Footwear"
        }
    ]
    output = await service.extract_behavior_batch(batch)
    assert len(output.items) == 1
    item = output.items[0]
    assert item.wishlist_intent in ["SHORTLISTING_COMPARISON", "ACTIVE_PURCHASE_INTENT"]
    assert item.external_workaround != ""
    assert item.journey_stage in ["POST_WISHLIST_EVALUATION", "COMPARISON", "CONSIDERATION", "WISHLIST_ADD"]
    assert item.confidence >= 0.0
