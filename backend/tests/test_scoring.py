import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.ingestion_service import IngestionService
from app.services.extraction_service import ExtractionService
from app.services.theming_service import ThemingService
from app.services.scoring_service import ScoringService


@pytest.mark.asyncio
async def test_deterministic_scoring_and_ranking(db_session: AsyncSession):
    csv_data = """source,source_url,source_date,text,category
reddit,https://reddit.com/r/IndianFashionAddicts/1,2024-02-14,"Wishlisted 4 kurtas but size M bust measurements are contradictory across Libas and Anouk.",Ethnic Wear
play_store,https://play.google.com/store/apps/details?id=com.myntra.android,2024-02-15,"The embroidery looks dull in buyer photo reviews compared to studio photos.",Ethnic Wear
app_store,https://apps.apple.com/in/app/myntra/id907394059,2024-02-16,"Cannot experiment with sizes now because return fee is charged.",Dresses
"""
    dataset = await IngestionService.ingest_csv_content(csv_data, "Scoring Test Batch", db_session)
    
    # Phase 2 extraction
    extraction_service = ExtractionService(db=db_session)
    await extraction_service.run_pipeline_for_dataset(dataset.id)

    # Phase 3 theming & scoring
    theming_service = ThemingService(db=db_session)
    await theming_service.discover_themes_for_dataset(dataset.id)

    scoring_service = ScoringService(db=db_session)
    opportunities = await scoring_service.create_and_score_opportunities(dataset.id)

    assert len(opportunities) >= 2

    # Check rank ordering
    previous_score = 100.0
    for idx, opp in enumerate(opportunities, start=1):
        assert opp.rank == idx
        assert opp.score is not None
        assert opp.score.final_opportunity_score <= previous_score
        assert "formula" in opp.score.score_calculation_explanation
        assert opp.score.score_calculation_explanation["is_reproducible"] is True
        previous_score = opp.score.final_opportunity_score
