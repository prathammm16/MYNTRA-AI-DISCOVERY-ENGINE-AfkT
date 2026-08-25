import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.ingestion_service import IngestionService
from app.services.extraction_service import ExtractionService
from app.services.theming_service import ThemingService
from app.models.theme import Theme


@pytest.mark.asyncio
async def test_theming_clustering_and_mapping(db_session: AsyncSession):
    csv_data = """source,source_url,source_date,text,category
reddit,https://reddit.com/r/IndianFashionAddicts/1,2024-02-14,"Wishlisted 3 kurtas but size M bust measurements are completely contradictory across Libas and Anouk.",Ethnic Wear
play_store,https://play.google.com/store/apps/details?id=com.myntra.android,2024-02-15,"The embroidery looks dull in buyer photo reviews compared to studio lighting.",Ethnic Wear
reddit,https://reddit.com/r/TwoXIndia/3,2024-02-16,"Cannot experiment with sizes now because return fee is charged.",Dresses
"""
    dataset = await IngestionService.ingest_csv_content(csv_data, "Theming Test Batch", db_session)
    
    # Run Phase 2 extraction
    extraction_service = ExtractionService(db=db_session)
    await extraction_service.run_pipeline_for_dataset(dataset.id)

    # Run Theming
    theming_service = ThemingService(db=db_session)
    themes = await theming_service.discover_themes_for_dataset(dataset.id)

    assert len(themes) >= 2
    for t in themes:
        assert t.evidence_count >= 1
        assert t.source_diversity_count >= 1
        assert t.title != ""
        assert t.primary_barrier_category != ""
