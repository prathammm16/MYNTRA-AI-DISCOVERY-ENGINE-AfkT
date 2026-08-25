import io
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.services.survey_service import SurveyService
from app.models.survey import RawSurveyResponse, NormalizedSurveyResponse


@pytest.mark.asyncio
async def test_survey_empty_state(db_session: AsyncSession):
    """Test that survey service returns clear awaiting state when no responses exist."""
    service = SurveyService(db=db_session)
    summary = await service.analyze_survey_responses()
    assert "Awaiting Real" in summary.status
    assert summary.total_responses_received == 0
    assert summary.eligible_responses_count == 0

    synthesis = await service.get_synthesis_comparison()
    assert synthesis.status == "Awaiting Real Google Form Survey Responses"
    assert synthesis.comparison_items[0].synthesis_classification == "Awaiting Real Survey Data"


@pytest.mark.asyncio
async def test_survey_csv_import_and_deduplication(db_session: AsyncSession):
    """Test importing CSV export with deduplication and normalization."""
    csv_content = """Timestamp,How often do you shop on Myntra?,Items in Wishlist,What happened to last saved item?,Why did you hesitate to buy?,Missing details,What outside apps did you use?,Workaround used,Willing to interview?,Email
2024-03-01 10:00:00,2-4 times a month,6-20 items,Waited for sale and postponed,Unsure about size fit,Contradictory brand size chart,YouTube try-on,Ordered 2 sizes,Yes,user1@example.com
2024-03-01 10:05:00,2-4 times a month,6-20 items,Waited for sale and postponed,Unsure about size fit,Contradictory brand size chart,YouTube try-on,Ordered 2 sizes,Yes,user1@example.com
2024-03-01 10:10:00,Rarely / don't shop,0 items,Forgotten,Price too high,None,None,None,No,user2@example.com
2024-03-01 10:15:00,Multiple times a week,20+ items,Purchased after 10 days,Return fees stopped dual sizes,Need buyer photo review,Reddit fashion threads,Visited offline mall,Yes,user3@example.com
"""
    service = SurveyService(db=db_session)
    upload_res = await service.import_google_form_export(
        file_bytes=csv_content.encode("utf-8"),
        filename="google_forms_export_test.csv"
    )

    assert upload_res.total_raw_rows == 4
    assert upload_res.new_responses_ingested == 3
    assert upload_res.duplicates_detected == 1
    assert upload_res.eligible_count == 2
    assert upload_res.ineligible_count == 1

    # Verify Analysis on Ingested Data
    summary = await service.analyze_survey_responses()
    assert summary.status == "REAL SURVEY DATA ANALYZED"
    assert summary.eligible_responses_count == 2
    assert summary.ineligible_responses_count == 1
    assert len(summary.top_hesitation_barriers_ranking) >= 1

    # Verify Synthesis
    synthesis = await service.get_synthesis_comparison()
    assert synthesis.status == "READY FOR SYNTHESIS"


@pytest.mark.asyncio
async def test_survey_api_endpoints(client: AsyncClient):
    """Test all survey API endpoints with multipart file upload."""
    # 1. Summary before upload
    res1 = await client.get("/api/v1/survey/summary")
    assert res1.status_code == 200

    # 2. Upload CSV
    csv_bytes = b"""Timestamp,Shopping Frequency,Wishlist Count,Outcome,Hesitation Reason,Missing Info,External Search,Workaround,Interview,Email
2024-03-02 12:00:00,2-4 times a month,6-20 items,Postponed,Unsure about size fit,Size chart inconsistency,YouTube,Checked other app,Yes,test@myntra.com
"""
    files = {"file": ("form_export.csv", csv_bytes, "text/csv")}
    upload_res = await client.post("/api/v1/survey/upload", files=files)
    assert upload_res.status_code == 201
    data = upload_res.json()
    assert data["new_responses_ingested"] == 1
    assert data["eligible_count"] == 1

    # 3. List responses
    list_res = await client.get("/api/v1/survey/responses?eligible_only=true")
    assert list_res.status_code == 200
    responses = list_res.json()
    assert len(responses) >= 1
    assert responses[0]["is_eligible"] == True

    # 4. Summary after upload
    res2 = await client.get("/api/v1/survey/summary")
    assert res2.status_code == 200
    summary_data = res2.json()
    assert summary_data["eligible_responses_count"] >= 1

    # 5. Synthesis comparison
    syn_res = await client.get("/api/v1/survey/synthesis")
    assert syn_res.status_code == 200
    syn_data = syn_res.json()
    assert len(syn_data["comparison_items"]) == 4
