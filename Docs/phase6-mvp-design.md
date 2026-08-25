# Phase 6 MVP Design: Wishlist Decision Copilot (Simplified)

**Project:** Myntra Pulse — Wishlist Decision Copilot  
**Validated Problem:** Price-sensitive Myntra wishlist users often postpone purchasing saved fashion items because they are uncertain whether they should buy at the current price or wait for a discount. This postponement results in conversion drop-offs and items selling out.  
**Target User:** Price-sensitive Myntra shoppers who use the wishlist as a passive price-watching buffer.  
**Primary Business Metric:** 30-Day Wishlist-to-Purchase Conversion Rate  

---

## 1. Core User Journey

1. **Product Configuration:** The user enters wishlist product details: Product Name (Required), Product URL (Optional), Current Price (Required), Original Price (Optional), Target Price (Required), and Category (Optional).
2. **AI Evaluation:** The decision engine evaluates only the available information and calculates discounts or target price triggers without fabricating any missing data.
3. **Decision Support Delivery:** The system displays a transparent AI Decision Card detailing the recommendation, confidence, reasons, evidence used, missing info, and next step.

---

## 2. AI-Powered Functionality & Logic

The copilot implements transparent rules based strictly on verified inputs:

### Recommendation & Confidence Matrix:

| Condition | Decision | Confidence | Core Reasoning (Why) | Next Step (Action) |
| :--- | :---: | :---: | :--- | :--- |
| **Current Price $\le$ Target Price** | **BUY NOW** | **High** (if original price is provided) / **Medium** (otherwise) | Current price is at or below the target price. Discount is calculated relative to original price if provided. | Purchase this product now while it satisfies your target price. |
| **Current Price $>$ Target Price** AND **Historical Low $\le$ Target Price** | **WAIT** | **High** | Price is above target, but historical low prices (available in demo data) prove target is historically achievable during coupons/flash sales. | Wait for the next promotional event or weekend flash sale when the price is likely to drop. |
| **Current Price $>$ Target Price** AND **Original Price exists** (No history) | **MONITOR** | **Medium** | Price is above target but a discount is available. Lack of historical price trends makes wait-time uncertain. | Monitor this product and reassess when new pricing or sale information becomes available. |
| **Current Price $>$ Target Price** AND **No Original Price** AND **No History** | **INSUFFICIENT EVIDENCE** | **Low** | Price is above target. No discount percentage can be calculated and no historical low prices are available. | Add the original price or track this product over time to build historical pricing evidence. |

---

## 3. Evidence & Uncertainty Handling

* **No Hallucinations:** The engine does not predict future prices or guess discounts.
* **Insufficient Evidence:** If required price details are missing, or if the price is above target and no price history or original price exists, it returns `INSUFFICIENT EVIDENCE`.
* **Explicit Missing Data:** Lists exactly what information is absent in a dedicated "Missing / Unavailable Information" card.

---

## 4. What the MVP Intentionally Does NOT Do

* **No Price Drop Tracking Cards:** Removed all fake price drop alerts or price trends tracking for custom user products unless actual historical data exists.
* **No Stock Vitality Alerts:** Removed all fake real-time inventory monitoring, low-stock warnings, and stock scarcity alerts.
* **No Predictive Price/Sale Forecasting:** Excluded all future price and sale prediction models.
* **No Automated Purchasing:** The application does not automatically buy products.

---

## 5. Demo Mode Strategy

* Separate preloaded sample data scenarios remain strictly for testing and validation.
* They are prominently marked with: **`DEMO MODE — SAMPLE DATA (This scenario uses pre-configured sample data for testing purposes only)`**.
* Real user-tracked items do not display mock or fabricated historical prices or reviews.
