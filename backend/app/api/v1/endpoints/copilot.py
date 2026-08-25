from typing import List
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.copilot_service import CopilotService
from app.schemas.copilot import (
    CopilotProductDTO,
    CopilotProductCreateDTO,
    CopilotProductUpdateTargetDTO
)

router = APIRouter(prefix="/copilot", tags=["Wishlist Decision Copilot"])


@router.get(
    "/products",
    response_model=List[CopilotProductDTO],
    summary="List Tracked Wishlist Products",
    description="Retrieve all tracked products along with their decision-support recommendation and confidence level."
)
async def list_tracked_products(
    include_demo: bool = Query(True, description="Include demo products in listing"),
    db: AsyncSession = Depends(get_db)
) -> List[CopilotProductDTO]:
    service = CopilotService(db=db)
    return await service.list_products(include_demo=include_demo)


@router.post(
    "/products",
    response_model=CopilotProductDTO,
    status_code=status.HTTP_201_CREATED,
    summary="Track a New Product",
    description="Add a new Myntra wishlist product for tracking, pricing analysis, and decision copilot recommendations."
)
async def track_product(
    payload: CopilotProductCreateDTO,
    db: AsyncSession = Depends(get_db)
) -> CopilotProductDTO:
    service = CopilotService(db=db)
    return await service.create_product(payload)


@router.get(
    "/products/{product_id}",
    response_model=CopilotProductDTO,
    summary="Get Product Recommendation Details",
    description="Retrieve full pricing details, tracking history, and decision-support reasoning for a single product."
)
async def get_product_recommendation(
    product_id: str,
    db: AsyncSession = Depends(get_db)
) -> CopilotProductDTO:
    service = CopilotService(db=db)
    return await service.get_product(product_id)


@router.put(
    "/products/{product_id}/target",
    response_model=CopilotProductDTO,
    summary="Update Target Price",
    description="Modify the target price trigger for a wishlisted product to recalculate the buy decision."
)
async def update_target_price(
    product_id: str,
    payload: CopilotProductUpdateTargetDTO,
    db: AsyncSession = Depends(get_db)
) -> CopilotProductDTO:
    service = CopilotService(db=db)
    return await service.update_target_price(product_id, payload.target_price)


@router.put(
    "/products/{product_id}/monitor",
    response_model=CopilotProductDTO,
    summary="Toggle Product Monitoring",
    description="Enable or disable monitoring/tracking alerts for a wishlisted product."
)
async def toggle_product_monitoring(
    product_id: str,
    is_monitoring: bool = Query(True, description="Set whether to actively monitor the product"),
    db: AsyncSession = Depends(get_db)
) -> CopilotProductDTO:
    service = CopilotService(db=db)
    return await service.toggle_monitoring(product_id, is_monitoring)


@router.post(
    "/demo/seed",
    response_model=List[CopilotProductDTO],
    summary="Seed Demo Scenarios",
    description="Clear existing demo products and seed the three standard Phase 6 Copilot demo products: BUY NOW, WAIT, and INSUFFICIENT EVIDENCE."
)
async def seed_demo_products(
    db: AsyncSession = Depends(get_db)
) -> List[CopilotProductDTO]:
    service = CopilotService(db=db)
    return await service.seed_demo_scenarios()
