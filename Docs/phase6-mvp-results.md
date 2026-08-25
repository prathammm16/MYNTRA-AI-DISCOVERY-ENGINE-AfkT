# Phase 6 MVP Results: Wishlist Decision Copilot (Simplified)

**Project:** Myntra Pulse — Wishlist Decision Copilot  
**Status:** Simplified MVP Built, Verified, and Ready for Deployment  

---

## 1. Final MVP Features

The simplified, functional MVP directly addresses timing uncertainty for price-sensitive Myntra users:
- **Header & Subtitle:** Prominently details the core purpose: *"Wishlist Decision Copilot: Add product details and get AI-powered guidance based on the information available."*
- **Clean Ingest Form:** User can input Product Name, URL (Optional), Current Price, Original Price (Optional), Target Price, and Category (Optional).
- **"How it works" Guideline:** A scannable 3-step walkthrough placed below the form explaining the input, evaluation, and recommendation process.
- **Hierarchical Decision Cards:** Shows the selected product detail view:
  - *Product Summary:* Category, name, current price, original price (if available), and target price.
  - *AI Recommendation:* The most prominent card displaying `BUY NOW`, `WAIT`, `MONITOR`, or `INSUFFICIENT EVIDENCE`.
  - *Confidence Rating:* Rated High, Medium, or Low.
  - *Why Bullet Points:* Concise, evidence-backed reasons explaining the trigger logic.
  - *Next Step:* A practical next action (e.g. monitor, buy, or wait).
  - *Information Split:* Cleanly separates verified available data from missing unavailable information (e.g. original price, history, or sale dates).
- **Seeded Demo Mode:** Standard demo scenarios are kept strictly for testing and are prominently labeled: **`DEMO MODE — SAMPLE DATA`** to prevent confusion with real Myntra data.
- **Telemetry Event Log:** Simulates success event tracking for user actions.

---

## 2. Features Removed

To maintain strict data integrity and avoid displaying features the MVP cannot support:
- Removed **Price Drop Tracking cards** from the product setup page.
- Removed **Stock Volatility Alerts**, low-stock warning logic, and inventory monitoring.
- Removed all **future price/sale predictions** and discount forecasting.
- Cleaned up any **fake urgency or scarcity metrics** from the detail card views.

---

## 3. Decision Logic Implemented

The FastAPI service parses available parameters and yields:
- **BUY NOW:** satisfy target price condition (`current_price <= target_price`).
- **WAIT:** trigger when price is above target, but price history records prove target price is achievable during sales.
- **MONITOR:** trigger when price is above target, original price exists, but no history is present to suggest a waiting time.
- **INSUFFICIENT EVIDENCE:** trigger when required prices are invalid, or if the price is above target and both original price and history are missing.

---

## 4. Test Verification Results

We verified the decision logic against all 8 mandated test scenarios at `backend/tests/test_copilot.py`:
1. *Valid product satisfied:* Current price ₹900, Target ₹1000 $\rightarrow$ `BUY NOW` (Confidence: Medium).
2. *Product with original price:* Current ₹900, Original ₹1200, Target ₹1000 $\rightarrow$ `BUY NOW` (Confidence: High) with a 25.0% discount.
3. *Target price below current:* Current ₹1200, Original ₹1500, Target ₹1000 $\rightarrow$ `MONITOR` (Confidence: Medium).
4. *Target price equal to current:* Current ₹1000, Target ₹1000 $\rightarrow$ `BUY NOW`.
5. *Missing optional fields:* Category and URL omitted $\rightarrow$ parses and evaluates normally.
6. *Invalid price input:* Negative current price $\rightarrow$ returns `INSUFFICIENT EVIDENCE` (Confidence: Low).
7. *Missing required fields:* Omitted current price $\rightarrow$ returns `INSUFFICIENT EVIDENCE`.
8. *Insufficient information:* Current ₹1299, Target ₹1000, no original price, no history $\rightarrow$ returns `INSUFFICIENT EVIDENCE` (Confidence: Low).

**Result:** All 25 backend tests passed successfully in 3.06s.

---

## 5. Files Modified

- [**`backend/app/schemas/copilot.py`**](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/backend/app/schemas/copilot.py) — Added `next_step` to response model.
- [**`backend/app/services/copilot_service.py`**](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/backend/app/services/copilot_service.py) — Simplified decision logic.
- [**`backend/tests/test_copilot.py`**](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/backend/tests/test_copilot.py) — Added 8 test scenarios.
- [**`frontend/src/lib/api.ts`**](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/frontend/src/lib/api.ts) — Added `next_step` property.
- [**`frontend/src/app/page.tsx`**](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/frontend/src/app/page.tsx) — Simplified layout.
