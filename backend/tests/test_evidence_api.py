import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_end_to_end_phase2_pipeline(client: AsyncClient):
    """Verify complete Phase 2 data flow: Ingestion -> Analysis -> Evidence Traceability."""
    # 1. Ingest preloaded dataset
    ingest_res = await client.post(
        "/api/v1/datasets/ingest-preloaded",
        json={"dataset_name": "E2E Test Batch", "is_demo": False}
    )
    assert ingest_res.status_code == 201
    dataset_data = ingest_res.json()
    dataset_id = dataset_data["dataset_id"]
    assert dataset_data["records_ingested"] >= 15
    assert dataset_data["status"] == "PENDING"

    # 2. Trigger Phase 2 analysis synchronously
    analyze_res = await client.post(f"/api/v1/datasets/{dataset_id}/analyze?sync=true")
    assert analyze_res.status_code == 202
    assert analyze_res.json()["status"] == "COMPLETED"

    # 3. Check status endpoint
    status_res = await client.get(f"/api/v1/analysis/{dataset_id}/status")
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["status"] == "COMPLETED"
    assert status_data["progress_percentage"] == 100.0
    assert status_data["processed_records"] >= 15
    assert status_data["relevant_records"] >= 10

    # 4. Query Evidence Explorer endpoint
    evidence_res = await client.get(f"/api/v1/evidence?dataset_id={dataset_id}")
    assert evidence_res.status_code == 200
    evidence_data = evidence_res.json()
    assert evidence_data["total"] >= 15
    assert len(evidence_data["items"]) >= 15

    # Inspect first item to verify complete Raw -> Normalized -> Analyzed traceability
    first_item = evidence_data["items"][0]
    assert first_item["raw"]["raw_text"] != ""
    assert first_item["raw"]["source_url"].startswith("http")
    assert first_item["normalized"] is not None
    assert first_item["normalized"]["text_hash"] != ""
    assert first_item["normalized"]["relevance_label"] in ["RELEVANT", "PARTIALLY_RELEVANT", "IRRELEVANT", "UNCLEAR"]

    # 5. Query Single Evidence Drill-down
    single_evidence_id = first_item["evidence_id"]
    single_res = await client.get(f"/api/v1/evidence/{single_evidence_id}")
    assert single_res.status_code == 200
    single_data = single_res.json()
    assert single_data["evidence_id"] == single_evidence_id
    assert single_data["raw"]["id"] == single_evidence_id
