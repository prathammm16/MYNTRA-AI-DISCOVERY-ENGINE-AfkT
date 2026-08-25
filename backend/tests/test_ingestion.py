import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.ingestion_service import IngestionService
from app.core.exceptions import ValidationException


@pytest.mark.asyncio
async def test_valid_csv_ingestion(db_session: AsyncSession):
    csv_data = """source,source_url,source_date,text,category
reddit,https://reddit.com/r/IndianFashionAddicts/comments/test,2024-02-14,"Wishlisted three kurtas but sizes were confusing.",Ethnic Wear
play_store,https://play.google.com/store/apps/details?id=com.myntra.android,2024-02-15,"Waited for sale but size M sold out.",Western Wear
"""
    dataset = await IngestionService.ingest_csv_content(
        csv_content=csv_data,
        dataset_name="Test Ingest",
        db=db_session
    )
    assert dataset.id is not None
    assert dataset.total_records == 2
    assert "reddit" in dataset.source_types
    assert "play_store" in dataset.source_types


@pytest.mark.asyncio
async def test_missing_required_column_rejection(db_session: AsyncSession):
    # Missing 'text' column
    bad_csv = """source,source_url,source_date
reddit,https://reddit.com/r/test,2024-02-14
"""
    with pytest.raises(ValidationException) as exc_info:
        await IngestionService.ingest_csv_content(
            csv_content=bad_csv,
            dataset_name="Bad CSV",
            db=db_session
        )
    assert "Missing required columns" in str(exc_info.value.message)


@pytest.mark.asyncio
async def test_csv_injection_and_url_sanitization(db_session: AsyncSession):
    csv_data = """source,source_url,source_date,text
reddit,javascript:alert(1),2024-02-14,"=1+1 Formula Injection test"
"""
    dataset = await IngestionService.ingest_csv_content(
        csv_content=csv_data,
        dataset_name="Sanitization Test",
        db=db_session
    )
    assert dataset.total_records == 1
    # Check that javascript: URL was blocked and formula injection was escaped
    from sqlalchemy import select
    from app.models.evidence import RawEvidence
    stmt = select(RawEvidence).where(RawEvidence.dataset_id == dataset.id)
    result = await db_session.execute(stmt)
    raw = result.scalar_one()
    assert raw.source_url == "https://unavailable.source"
    assert raw.raw_text.startswith("'=")
