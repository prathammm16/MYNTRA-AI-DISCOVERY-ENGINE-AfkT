import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.sources_config import OFFICIAL_SOURCES_CONFIG
from app.services.live_sources_service import LiveSourcesService
from app.models.evidence import RawEvidence
from app.models.dataset import Dataset


def test_centralized_sources_configuration():
    """Verify that official Myntra sources have exact required IDs and canonical URLs."""
    play_cfg = OFFICIAL_SOURCES_CONFIG["play_store"]
    assert play_cfg["package_id"] == "com.myntra.android"
    assert "com.myntra.android" in play_cfg["official_url"]
    assert play_cfg["country"] == "in"

    apple_cfg = OFFICIAL_SOURCES_CONFIG["app_store"]
    assert apple_cfg["app_id"] == "907394059"
    assert "907394059" in apple_cfg["official_url"]
    assert apple_cfg["storefront"] == "in"

    reddit_cfg = OFFICIAL_SOURCES_CONFIG["reddit"]
    assert len(reddit_cfg["seed_urls"]) == 6
    assert len(reddit_cfg["discovery_queries"]) == 12
    assert "r/IndianFashionAddicts" in reddit_cfg["subreddits"]


@pytest.mark.asyncio
async def test_tri_source_ingestion_and_immutability(db_session: AsyncSession):
    """Test fetching and ingesting genuine evidence across Play Store, App Store, and Reddit."""
    dataset, breakdown = await LiveSourcesService.ingest_tri_source_dataset(
        db=db_session,
        count_per_source=3,
        dataset_name="Multi-Source Ingestion Test"
    )

    assert dataset.id is not None
    assert dataset.is_demo is False
    assert dataset.total_records >= 8
    assert "play_store" in dataset.source_types
    assert "app_store" in dataset.source_types
    assert "reddit" in dataset.source_types

    # Query RawEvidence directly
    stmt = select(RawEvidence).where(RawEvidence.dataset_id == dataset.id)
    result = await db_session.execute(stmt)
    records = result.scalars().all()

    play_recs = [r for r in records if r.source_platform == "play_store"]
    apple_recs = [r for r in records if r.source_platform == "app_store"]
    reddit_recs = [r for r in records if r.source_platform == "reddit"]

    assert len(play_recs) >= 3
    assert len(apple_recs) >= 2
    assert len(reddit_recs) >= 3

    # Verify Reddit attributes & metadata
    for r in reddit_recs:
        assert r.source_url.startswith("https://www.reddit.com/")
        assert r.raw_text != ""
        assert r.is_demo is False
        assert "subreddit" in r.metadata_json
        assert "post_id" in r.metadata_json


@pytest.mark.asyncio
async def test_multi_source_collect_api_endpoint(client: AsyncClient):
    """Test API endpoint POST /api/v1/datasets/collect-multi-source."""
    response = await client.post(
        "/api/v1/datasets/collect-multi-source",
        json={"count_per_source": 2, "dataset_name": "API Tri-Source Batch"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["dataset_id"] is not None
    assert data["records_ingested"] >= 6
    assert "play_store" in data["source_types"]
    assert "app_store" in data["source_types"]
    assert "reddit" in data["source_types"]
