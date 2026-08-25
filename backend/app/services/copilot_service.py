from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.models.copilot import CopilotProduct
from app.schemas.copilot import (
    CopilotProductCreateDTO,
    CopilotDecisionSupportDTO,
    CopilotProductDTO
)
from app.core.exceptions import EntityNotFoundException, ValidationException


class CopilotService:
    """Service to manage tracked wishlist items and compute decision support recommendations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    @staticmethod
    def compute_decision_support(product: CopilotProduct) -> CopilotDecisionSupportDTO:
        """Analyze pricing and available details to generate transparent decision recommendations."""
        current_price = product.current_price
        target_price = product.target_price
        original_price = product.original_price
        historical_prices = product.historical_prices or []

        # Validation checks
        if current_price is None or target_price is None or current_price < 0 or target_price < 0:
            return CopilotDecisionSupportDTO(
                decision="INSUFFICIENT EVIDENCE",
                confidence="Low",
                why=["Product price values are missing or invalid."],
                evidence_used=[],
                missing_information=["Valid Current Price", "Valid Target Price"],
                next_step="Please enter valid Current Price and Target Price."
            )

        evidence = [
            f"Current price: ₹{current_price:,.0f}",
            f"Target price: ₹{target_price:,.0f}"
        ]
        
        missing = []
        
        if original_price:
            evidence.append(f"Original price: ₹{original_price:,.0f}")
            if original_price > current_price:
                discount_pct = ((original_price - current_price) / original_price) * 100
                evidence.append(f"Calculable discount: {discount_pct:.1f}%")
        else:
            missing.append("Original retail price")

        if historical_prices:
            hist_prices = [h.get("price") for h in historical_prices if h.get("price") is not None]
            if hist_prices:
                min_hist = min(hist_prices)
                evidence.append(f"Verified historical low price: ₹{min_hist:,.0f}")
            else:
                min_hist = None
        else:
            min_hist = None
            missing.append("Historical price behaviour")

        missing.append("Future sale information")

        why_reasons = []
        price_met = current_price <= target_price

        if price_met:
            why_reasons.append(f"The current price (₹{current_price:,.0f}) is at or below your target price (₹{target_price:,.0f}).")
            if original_price and original_price > current_price:
                discount_pct = ((original_price - current_price) / original_price) * 100
                why_reasons.append(f"A discount of {discount_pct:.1f}% is currently available relative to the retail price.")
            
            decision = "BUY NOW"
            confidence = "High" if original_price else "Medium"
            next_step = "Purchase this product now while it satisfies your target price."

        else:
            # Current price is above target price
            why_reasons.append(f"The current price (₹{current_price:,.0f}) is above your target price (₹{target_price:,.0f}).")
            
            if min_hist is not None and min_hist <= target_price:
                # Target is historically achievable
                why_reasons.append(f"Historical low price (₹{min_hist:,.0f}) proves your target price is achievable during promotions or weekend flash sales.")
                decision = "WAIT"
                confidence = "High"
                next_step = "Wait for the next promotional event or weekend flash sale when the price is likely to drop."
            elif original_price:
                # Target price above, but discount is available, no history
                discount_pct = ((original_price - current_price) / original_price) * 100
                why_reasons.append(f"A discount of {discount_pct:.1f}% is currently available.")
                why_reasons.append("There is not enough verified historical data to determine whether waiting is likely to result in a better price.")
                decision = "MONITOR"
                confidence = "Medium"
                next_step = "Monitor this product and reassess when new pricing or sale information becomes available."
            else:
                # No price history, no original price -> INSUFFICIENT EVIDENCE
                why_reasons.append("No original retail price is available to calculate discount structures.")
                why_reasons.append("No verified historical price behaviour is available to determine if waiting will result in a price drop.")
                why_reasons.append("Zero supporting data points are available to recommend waiting or monitoring safely.")
                decision = "INSUFFICIENT EVIDENCE"
                confidence = "Low"
                next_step = "Add the original price or track this product over time to build historical pricing evidence."

        return CopilotDecisionSupportDTO(
            decision=decision,
            confidence=confidence,
            why=why_reasons,
            evidence_used=evidence,
            missing_information=missing,
            next_step=next_step
        )

    async def list_products(self, include_demo: bool = True) -> List[CopilotProductDTO]:
        """List all tracked products with computed decision insights."""
        stmt = select(CopilotProduct)
        if not include_demo:
            stmt = stmt.where(CopilotProduct.is_demo == False)
        stmt = stmt.order_by(CopilotProduct.created_at.desc())
        res = await self.db.execute(stmt)
        products = res.scalars().all()
        
        dtos = []
        for p in products:
            decision_dto = self.compute_decision_support(p)
            p_dto = CopilotProductDTO(
                id=p.id,
                product_name=p.product_name,
                product_url=p.product_url,
                current_price=p.current_price,
                original_price=p.original_price,
                target_price=p.target_price,
                is_monitoring=p.is_monitoring,
                category=p.category,
                historical_prices=p.historical_prices,
                size_statuses=p.size_statuses,
                review_insights=p.review_insights,
                is_demo=p.is_demo,
                demo_scenario=p.demo_scenario,
                created_at=p.created_at,
                updated_at=p.updated_at,
                decision_copilot_result=decision_dto
            )
            dtos.append(p_dto)
        return dtos

    async def get_product(self, product_id: str) -> CopilotProductDTO:
        """Retrieve a specific tracked product with computed decision insights."""
        stmt = select(CopilotProduct).where(CopilotProduct.id == product_id)
        res = await self.db.execute(stmt)
        p = res.scalar_one_or_none()
        if not p:
            raise EntityNotFoundException("CopilotProduct", product_id)
            
        decision_dto = self.compute_decision_support(p)
        return CopilotProductDTO(
            id=p.id,
            product_name=p.product_name,
            product_url=p.product_url,
            current_price=p.current_price,
            original_price=p.original_price,
            target_price=p.target_price,
            is_monitoring=p.is_monitoring,
            category=p.category,
            historical_prices=p.historical_prices,
            size_statuses=p.size_statuses,
            review_insights=p.review_insights,
            is_demo=p.is_demo,
            demo_scenario=p.demo_scenario,
            created_at=p.created_at,
            updated_at=p.updated_at,
            decision_copilot_result=decision_dto
        )

    async def create_product(self, payload: CopilotProductCreateDTO) -> CopilotProductDTO:
        """Create and track a new user-configured product."""
        if payload.current_price < 0 or payload.target_price < 0:
            raise ValidationException("Price values cannot be negative.")

        product = CopilotProduct(
            product_name=payload.product_name,
            product_url=payload.product_url,
            current_price=payload.current_price,
            original_price=payload.original_price,
            target_price=payload.target_price,
            category=payload.category,
            historical_prices=[],
            size_statuses={},
            review_insights=[],
            is_demo=False,
            demo_scenario=None
        )
        self.db.add(product)
        await self.db.commit()
        await self.db.refresh(product)
        
        decision_dto = self.compute_decision_support(product)
        return CopilotProductDTO(
            id=product.id,
            product_name=product.product_name,
            product_url=product.product_url,
            current_price=product.current_price,
            original_price=product.original_price,
            target_price=product.target_price,
            is_monitoring=product.is_monitoring,
            category=product.category,
            historical_prices=product.historical_prices,
            size_statuses=product.size_statuses,
            review_insights=product.review_insights,
            is_demo=product.is_demo,
            demo_scenario=product.demo_scenario,
            created_at=product.created_at,
            updated_at=product.updated_at,
            decision_copilot_result=decision_dto
        )

    async def update_target_price(self, product_id: str, target_price: float) -> CopilotProductDTO:
        """Update the user's target price for a tracked product."""
        if target_price < 0:
            raise ValidationException("Target price cannot be negative.")

        stmt = select(CopilotProduct).where(CopilotProduct.id == product_id)
        res = await self.db.execute(stmt)
        p = res.scalar_one_or_none()
        if not p:
            raise EntityNotFoundException("CopilotProduct", product_id)
            
        p.target_price = target_price
        await self.db.commit()
        await self.db.refresh(p)
        
        decision_dto = self.compute_decision_support(p)
        return CopilotProductDTO(
            id=p.id,
            product_name=p.product_name,
            product_url=p.product_url,
            current_price=p.current_price,
            original_price=p.original_price,
            target_price=p.target_price,
            is_monitoring=p.is_monitoring,
            category=p.category,
            historical_prices=p.historical_prices,
            size_statuses=p.size_statuses,
            review_insights=p.review_insights,
            is_demo=p.is_demo,
            demo_scenario=p.demo_scenario,
            created_at=p.created_at,
            updated_at=p.updated_at,
            decision_copilot_result=decision_dto
        )

    async def toggle_monitoring(self, product_id: str, is_monitoring: bool) -> CopilotProductDTO:
        """Toggle monitoring status of a product."""
        stmt = select(CopilotProduct).where(CopilotProduct.id == product_id)
        res = await self.db.execute(stmt)
        p = res.scalar_one_or_none()
        if not p:
            raise EntityNotFoundException("CopilotProduct", product_id)
            
        p.is_monitoring = is_monitoring
        await self.db.commit()
        await self.db.refresh(p)
        
        decision_dto = self.compute_decision_support(p)
        return CopilotProductDTO(
            id=p.id,
            product_name=p.product_name,
            product_url=p.product_url,
            current_price=p.current_price,
            original_price=p.original_price,
            target_price=p.target_price,
            is_monitoring=p.is_monitoring,
            category=p.category,
            historical_prices=p.historical_prices,
            size_statuses=p.size_statuses,
            review_insights=p.review_insights,
            is_demo=p.is_demo,
            demo_scenario=p.demo_scenario,
            created_at=p.created_at,
            updated_at=p.updated_at,
            decision_copilot_result=decision_dto
        )

    async def seed_demo_scenarios(self) -> List[CopilotProductDTO]:
        """Ensure standard demo scenarios are loaded into the database, clearing previous demo products."""
        # 1. Delete previous demo products
        stmt_del = delete(CopilotProduct).where(CopilotProduct.is_demo == True)
        await self.db.execute(stmt_del)
        await self.db.commit()

        # 2. Add Scenario A: BUY NOW supported
        scenario_a = CopilotProduct(
            product_name="Roadster Denim Jacket [DEMO DATA]",
            product_url="https://www.myntra.com/jackets/roadster/demo-denim-jacket",
            current_price=1199.00,
            original_price=1999.00,
            target_price=1200.00,
            category="Denim",
            is_demo=True,
            demo_scenario="scenario_a",
            historical_prices=[
                {"date": "2026-08-10", "price": 1499.00},
                {"date": "2026-08-12", "price": 1399.00},
                {"date": "2026-08-15", "price": 1199.00}
            ],
            size_statuses={"S": "Low Stock (only 2 left)", "M": "Low Stock (only 1 left)", "L": "In Stock", "XL": "In Stock"},
            review_insights=[
                "Highly rated denim jacket with heavy-weight fabric drape.",
                "Stitching holds up well; real-world photos show color matches studio model."
            ]
        )
        self.db.add(scenario_a)

        # 3. Add Scenario B: WAIT recommended
        scenario_b = CopilotProduct(
            product_name="Libas Ethnic Kurta [DEMO DATA]",
            product_url="https://www.myntra.com/kurtas/libas/demo-ethnic-kurta",
            current_price=1899.00,
            original_price=2499.00,
            target_price=1499.00,
            category="Ethnic Wear",
            is_demo=True,
            demo_scenario="scenario_b",
            historical_prices=[
                {"date": "2026-08-01", "price": 1899.00},
                {"date": "2026-08-07", "price": 1399.00},  # Price dropped below target during weekend flash sale!
                {"date": "2026-08-10", "price": 1899.00}
            ],
            size_statuses={"S": "In Stock", "M": "In Stock", "L": "In Stock", "XL": "In Stock"},
            review_insights=[
                "Average cotton blend fabric, size runs slightly larger than nominal M.",
                "Real photos reveal stitching holds well but color is slightly less vibrant than studio lights."
            ]
        )
        self.db.add(scenario_b)

        # 4. Add Scenario C: INSUFFICIENT EVIDENCE (Incomplete info)
        scenario_c = CopilotProduct(
            product_name="Tokyo Talkies Wide-Leg Trousers [DEMO DATA]",
            product_url="https://www.myntra.com/trousers/tokyo-talkies/demo-wide-leg",
            current_price=1299.00,
            original_price=None,  # Missing original price
            target_price=1000.00,
            category="Western Wear",
            is_demo=True,
            demo_scenario="scenario_c",
            historical_prices=[],  # Missing price history
            size_statuses={},     # Missing stock status
            review_insights=[]    # Missing review insights
        )
        self.db.add(scenario_c)

        await self.db.commit()
        return await self.list_products(include_demo=True)
