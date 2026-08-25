from typing import Optional, List, Dict, Any
from sqlalchemy import String, Float, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid


class CopilotProduct(Base, TimestampMixin):
    """Database model to store tracked wishlist items for decision copilot analysis."""
    __tablename__ = "copilot_products"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    product_name: Mapped[str] = mapped_column(String(255), nullable=False)
    product_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    
    current_price: Mapped[float] = mapped_column(Float, nullable=False)
    original_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    target_price: Mapped[float] = mapped_column(Float, nullable=False)
    
    is_monitoring: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Store dynamic fields as JSON
    historical_prices: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    size_statuses: Mapped[Dict[str, str]] = mapped_column(JSON, default=dict, nullable=False)
    review_insights: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    
    # Demo flag
    is_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    demo_scenario: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    def __repr__(self) -> str:
        return f"<CopilotProduct(id={self.id}, name={self.product_name}, target={self.target_price})>"
