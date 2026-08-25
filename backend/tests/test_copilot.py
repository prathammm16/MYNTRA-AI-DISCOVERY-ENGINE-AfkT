import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.copilot import CopilotProduct
from app.services.copilot_service import CopilotService


@pytest.mark.asyncio
async def test_mandated_copilot_scenarios(db_session: AsyncSession):
    """Test the 8 mandated test scenarios for the simplified Wishlist Decision Copilot."""
    service = CopilotService(db=db_session)
    
    # 1. Valid product with current price and target price (satisfied trigger -> BUY NOW)
    p_1 = CopilotProduct(
        product_name="Basic T-shirt",
        current_price=900.0,
        target_price=1000.0,
        original_price=None,
        historical_prices=[]
    )
    res_1 = service.compute_decision_support(p_1)
    assert res_1.decision == "BUY NOW"
    assert res_1.confidence == "Medium" # No original price to elevate confidence

    # 2. Product with original price and discount (satisfied trigger -> BUY NOW with high confidence)
    p_2 = CopilotProduct(
        product_name="Branded Jeans",
        current_price=900.0,
        target_price=1000.0,
        original_price=1200.0,
        historical_prices=[]
    )
    res_2 = service.compute_decision_support(p_2)
    assert res_2.decision == "BUY NOW"
    assert res_2.confidence == "High"
    assert any("Calculable discount: 25.0%" in e for e in res_2.evidence_used)

    # 3. Target price below current price with original price available (target unsatisfied -> MONITOR)
    p_3 = CopilotProduct(
        product_name="Designer Handbag",
        current_price=1200.0,
        target_price=1000.0,
        original_price=1500.0,
        historical_prices=[]
    )
    res_3 = service.compute_decision_support(p_3)
    assert res_3.decision == "MONITOR"
    assert res_3.confidence == "Medium"
    assert any("There is not enough verified historical data" in w for w in res_3.why)

    # 4. Target price equal to current price (satisfied trigger -> BUY NOW)
    p_4 = CopilotProduct(
        product_name="Casual Sneakers",
        current_price=1000.0,
        target_price=1000.0,
        original_price=None,
        historical_prices=[]
    )
    res_4 = service.compute_decision_support(p_4)
    assert res_4.decision == "BUY NOW"

    # 5. Missing optional fields (category/url are None -> parses and evaluates normally)
    p_5 = CopilotProduct(
        product_name="Winter Beanie",
        current_price=499.0,
        target_price=600.0,
        original_price=None,
        product_url=None,
        category=None,
        historical_prices=[]
    )
    res_5 = service.compute_decision_support(p_5)
    assert res_5.decision == "BUY NOW"

    # 6. Invalid price input (negative prices -> returns INSUFFICIENT EVIDENCE)
    p_6 = CopilotProduct(
        product_name="Faulty Product",
        current_price=-10.0,
        target_price=50.0,
        original_price=None,
        historical_prices=[]
    )
    res_6 = service.compute_decision_support(p_6)
    assert res_6.decision == "INSUFFICIENT EVIDENCE"
    assert res_6.confidence == "Low"

    # 7. Missing required fields (None values for price inputs -> returns INSUFFICIENT EVIDENCE)
    p_7 = CopilotProduct(
        product_name="Partially Loaded Product",
        current_price=None,
        target_price=500.0,
        original_price=None,
        historical_prices=[]
    )
    res_7 = service.compute_decision_support(p_7)
    assert res_7.decision == "INSUFFICIENT EVIDENCE"

    # 8. Insufficient information scenario (unsatisfied target price, no original price, no history -> INSUFFICIENT EVIDENCE)
    p_8 = CopilotProduct(
        product_name="Tokyo Talkies Wide-Leg Trousers",
        current_price=1299.0,
        target_price=1000.0,
        original_price=None,
        historical_prices=[]
    )
    res_8 = service.compute_decision_support(p_8)
    assert res_8.decision == "INSUFFICIENT EVIDENCE"
    assert res_8.confidence == "Low"
    assert any("No original retail price is available" in w for w in res_8.why)
    assert any("No verified historical price behaviour" in w for w in res_8.why)


@pytest.mark.asyncio
async def test_copilot_crud_and_endpoints(client: AsyncClient, db_session: AsyncSession):
    """Test all CRUD API endpoints for wishlist decision copilot."""
    # 1. Seed demo products
    res_seed = await client.post("/api/v1/copilot/demo/seed")
    assert res_seed.status_code == 200
    data_seed = res_seed.json()
    assert len(data_seed) == 3
    assert any(p["demo_scenario"] == "scenario_a" and p["decision_copilot_result"]["decision"] == "BUY NOW" for p in data_seed)
    assert any(p["demo_scenario"] == "scenario_b" and p["decision_copilot_result"]["decision"] == "WAIT" for p in data_seed)
    assert any(p["demo_scenario"] == "scenario_c" and p["decision_copilot_result"]["decision"] == "INSUFFICIENT EVIDENCE" for p in data_seed)

    # 2. Track custom product
    payload = {
        "product_name": "Premium T-shirt",
        "product_url": "https://www.myntra.com/tshirt/premium",
        "current_price": 999.0,
        "original_price": 1299.0,
        "target_price": 800.0,
        "category": "T-shirt"
    }
    res_create = await client.post("/api/v1/copilot/products", json=payload)
    assert res_create.status_code == 201
    created_product = res_create.json()
    assert created_product["product_name"] == "Premium T-shirt"
    assert created_product["decision_copilot_result"]["decision"] == "MONITOR" # Discount available, no history -> MONITOR

    # 3. Update target price
    res_update = await client.put(
        f"/api/v1/copilot/products/{created_product['id']}/target",
        json={"target_price": 1100.0}
      )
    assert res_update.status_code == 200
    updated_product = res_update.json()
    assert updated_product["target_price"] == 1100.0
    assert updated_product["decision_copilot_result"]["decision"] == "BUY NOW" # Now target met

    # 4. Toggle monitoring
    res_toggle = await client.put(f"/api/v1/copilot/products/{created_product['id']}/monitor?is_monitoring=false")
    assert res_toggle.status_code == 200
    toggled_product = res_toggle.json()
    assert toggled_product["is_monitoring"] is False
