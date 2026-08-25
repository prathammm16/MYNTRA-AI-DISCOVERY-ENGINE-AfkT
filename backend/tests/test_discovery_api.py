import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_end_to_end_phase3_discovery_api(client: AsyncClient):
    """Verify Phase 3 Discovery APIs: Run -> Summary -> Themes -> Opportunities -> Traceability Drill-down."""
    # 1. Ingest preloaded dataset
    ingest_res = await client.post(
        "/api/v1/datasets/ingest-preloaded",
        json={"dataset_name": "Phase 3 E2E Batch", "is_demo": False}
    )
    assert ingest_res.status_code == 201
    dataset_id = ingest_res.json()["dataset_id"]

    # 2. Run Phase 2 Extraction
    analyze_res = await client.post(f"/api/v1/datasets/{dataset_id}/analyze?sync=true")
    assert analyze_res.status_code == 202

    # 3. Run Phase 3 Discovery Pipeline
    discovery_res = await client.post(f"/api/v1/discovery/{dataset_id}/run")
    assert discovery_res.status_code == 200
    disc_data = discovery_res.json()
    assert disc_data["themes_count"] >= 3
    assert disc_data["opportunities_count"] >= 3

    # 4. Get Discovery Summary
    summary_res = await client.get(f"/api/v1/discovery/{dataset_id}/summary")
    assert summary_res.status_code == 200
    summary_data = summary_res.json()
    assert len(summary_data["themes"]) >= 3
    assert len(summary_data["ranked_opportunities"]) >= 3
    assert summary_data["ranked_opportunities"][0]["rank"] == 1
    assert summary_data["ranked_opportunities"][0]["score"] is not None

    # 5. Get Themes List & Detail
    themes_res = await client.get(f"/api/v1/themes?dataset_id={dataset_id}")
    assert themes_res.status_code == 200
    themes_list = themes_res.json()
    assert len(themes_list) >= 3

    first_theme_id = themes_list[0]["id"]
    theme_detail_res = await client.get(f"/api/v1/themes/{first_theme_id}")
    assert theme_detail_res.status_code == 200
    theme_detail = theme_detail_res.json()
    assert len(theme_detail["supporting_evidence"]) >= 1
    assert theme_detail["supporting_evidence"][0]["raw"]["source_url"].startswith("http")

    # 6. Get Opportunities List & Detail
    opps_res = await client.get(f"/api/v1/opportunities?dataset_id={dataset_id}")
    assert opps_res.status_code == 200
    opps_list = opps_res.json()
    assert len(opps_list) >= 3

    first_opp_id = opps_list[0]["id"]
    opp_detail_res = await client.get(f"/api/v1/opportunities/{first_opp_id}")
    assert opp_detail_res.status_code == 200
    opp_detail = opp_detail_res.json()
    assert opp_detail["rank"] == 1
    assert opp_detail["theme"] is not None
    assert len(opp_detail["supporting_evidence"]) >= 1
    assert opp_detail["score"]["final_opportunity_score"] > 0.0
    assert opp_detail["score"]["score_calculation_explanation"]["formula"] != ""
