import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.ingestion_service import IngestionService
from app.services.extraction_service import ExtractionService
from app.services.discovery_service import DiscoveryService
from app.services.research_service import ResearchService


@pytest.mark.asyncio
async def test_research_service_and_candidates(db_session: AsyncSession):
    csv_data = """source,source_url,source_date,text,category
reddit,https://reddit.com/r/IndianFashionAddicts/1,2024-02-14,"Wishlisted 4 kurtas but size M bust measurements are contradictory across Libas and Anouk.",Ethnic Wear
play_store,https://play.google.com/store/apps/details?id=com.myntra.android,2024-02-15,"The embroidery looks dull in buyer photo reviews compared to studio photos.",Ethnic Wear
app_store,https://apps.apple.com/in/app/myntra/id907394059,2024-02-16,"Cannot experiment with sizes now because return fee is charged.",Dresses
"""
    dataset = await IngestionService.ingest_csv_content(csv_data, "Research Service Test Batch", db_session)
    
    # Run Phase 2 & 3
    ext_service = ExtractionService(db=db_session)
    await ext_service.run_pipeline_for_dataset(dataset.id)

    disc_service = DiscoveryService(db=db_session)
    await disc_service.run_discovery_pipeline(dataset.id)

    # Test Research Service
    research_service = ResearchService(db=db_session)
    candidates = await research_service.get_top_research_candidates(dataset.id, limit=3)
    
    assert len(candidates) >= 2
    assert candidates[0].status == "RESEARCH CANDIDATE — NOT VALIDATED"
    assert len(candidates[0].unanswered_questions) >= 1
    assert candidates[0].why_affects_wishlist_conversion != ""

    # Test Blank Capture Structure
    blank_template = research_service.get_blank_capture_template(participant_id="P1")
    assert blank_template.participant_id == "P1"
    assert blank_template.barriers_encountered == "Awaiting Real Interview Data"
    assert len(blank_template.direct_quotes) == 0


@pytest.mark.asyncio
async def test_research_api_endpoints(client: AsyncClient):
    """Test all Phase 4 primary research endpoints."""
    # Ingest and run discovery first
    ingest_res = await client.post(
        "/api/v1/datasets/ingest-preloaded",
        json={"dataset_name": "Research API Test Batch", "is_demo": False}
    )
    dataset_id = ingest_res.json()["dataset_id"]
    await client.post(f"/api/v1/datasets/{dataset_id}/analyze?sync=true")
    await client.post(f"/api/v1/discovery/{dataset_id}/run")

    # 1. Candidates Endpoint
    cands_res = await client.get(f"/api/v1/research/candidates?dataset_id={dataset_id}")
    assert cands_res.status_code == 200
    cands = cands_res.json()
    assert len(cands) >= 2
    assert cands[0]["status"] == "RESEARCH CANDIDATE — NOT VALIDATED"

    # 2. Segment Hypotheses Endpoint
    segs_res = await client.get("/api/v1/research/segment-hypotheses")
    assert segs_res.status_code == 200
    segs = segs_res.json()
    assert len(segs) == 3
    assert "Users who" in segs[0]["segment_hypothesis"]

    # 3. Screener Endpoint
    scr_res = await client.get("/api/v1/research/screener")
    assert scr_res.status_code == 200
    scr = scr_res.json()
    assert len(scr["inclusion_criteria"]) >= 3
    assert len(scr["screening_questions"]) >= 3

    # 4. Interview Guide Endpoint
    guide_res = await client.get("/api/v1/research/interview-guide")
    assert guide_res.status_code == 200
    guide = guide_res.json()
    assert len(guide["core_sections"]) == 6
    assert len(guide["candidate_specific_probes"]) >= 3

    # 5. Capture Template Endpoint
    cap_res = await client.get("/api/v1/research/capture-template?participant_id=P1")
    assert cap_res.status_code == 200
    cap = cap_res.json()
    assert cap["participant_id"] == "P1"
    assert cap["barriers_encountered"] == "Awaiting Real Interview Data"

    # 6. Synthesis Framework Endpoint
    syn_res = await client.get("/api/v1/research/synthesis-framework")
    assert syn_res.status_code == 200
    syn = syn_res.json()
    assert len(syn) == 3
    assert syn[0]["validation_status"] == "Awaiting Real Interview Data"
