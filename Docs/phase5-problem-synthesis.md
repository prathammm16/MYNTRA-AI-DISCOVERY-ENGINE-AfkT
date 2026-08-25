# Phase 5 Problem Synthesis: Final Problem Definition

**Project:** Myntra Pulse — AI-Powered Wishlist Discovery Engine  
**Primary Business Metric:** 30-Day Wishlist-to-Purchase Conversion Rate ($\frac{\text{Users purchasing } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users adding } \ge 1 \text{ item to wishlist}}$)  
**Status:** Phase 5 Complete — Final Problem Defined  

---

## 1. Research Inputs

This synthesis is constructed strictly from the following empirical evidence bases:
1. **Phase 3 Scaled Discovery Summary:** Public text corpus analysis consisting of 1,123 raw records (Play Store: 597, App Store: 490, Reddit: 36 discussions) identifying 5 semantic behavioural themes.
2. **Primary User Research Survey:** Real Google Forms Excel export containing 7 actual responses, filtered to **5 eligible respondents** (`R_001`, `R_002`, `R_003`, `R_004`, `R_007`) who shop on Myntra and actively use the wishlist.

---

## 2. Evidence Strength Assessment

All research findings have been separated by their level of evidence across Phase 3 AI Discovery and the Primary Survey:

### A. Strong Evidence (Supported by both AI Discovery and Primary Survey)
* **Price Timing Hesitation:** Wait-for-sale behaviour is highly validated. Phase 3 contains 193 records citing price timing, while the Primary Survey shows 3 out of 5 eligible respondents (60.0%) saved items to wait for sales, and 4 out of 5 (80.0%) cited high price or waiting for sales as purchase barriers.
* **Sizing and Fit Uncertainty:** Sizing concerns halt cart additions. Phase 3 includes 56 records showing cross-brand sizing contradictions, while the Primary Survey reveals 2 out of 5 eligible respondents (40.0%) cited size/fit as a missing information gap, and 1 out of 5 (20.0%) cited size uncertainty as a direct purchase barrier.
* **Visual & Quality Trust Deficits:** Shoppers hesitate because studio photos mask garment texture/drape. Phase 3 contains 44 records showing photo trust gaps, while the Primary Survey has 1 out of 5 eligible respondents (20.0%) citing quality/material uncertainty, 1 (20.0%) needing real customer photos, and 1 (20.0%) needing better fabric details.

### B. Moderate Evidence (Supported strongly by one source but partially/implicitly by the other)
* **External Comparison Leakage:** Shoppers leave Myntra to verify deals and reviews. The Primary Survey shows 3 out of 5 eligible respondents (60.0%) conducted external research. In Phase 3, this is observed as a workaround where users copy product style codes to competitor platforms (Ajio, Tata Cliq).

### C. Weak / Insufficient Evidence (Cannot currently be confidently supported)
* **Return Convenience Fee Friction:** Phase 3 shows high return fee friction (89 records) because fees stop multi-size ordering. The Primary Survey has 0 out of 5 eligible respondents (0.0%) citing it, as the survey did not include return fee options and no user wrote it in.
* **Denim & Footwear Dimension Gaps:** Missing specs (inseam/arch support) stalled wishlists in 4 Phase 3 records. The Primary Survey has 0 out of 5 eligible respondents (0.0%) mentioning specific dimensional gaps, despite having footwear and trousers in their lists.

---

## 3. Problem Candidate Comparison

| Evaluation Metric | Candidate A: Price & Purchase Timing Uncertainty | Candidate B: Sizing Ambiguity & Cross-Brand Fit Inconsistency | Candidate C: Fabric Material & Drape Trust Deficit |
| :--- | :--- | :--- | :--- |
| **Evidence Strength** | **Strong** | **Strong** | **Strong** |
| **Supporting Signals** | 193 (Phase 3) + 4/5 (Survey) | 56 (Phase 3) + 2/5 (Survey) | 44 (Phase 3) + 1/5 (Survey) |
| **Primary Metric Alignment** | **High** (Directly impacts the 30-day conversion cycle). | **High** (Directly impacts wishlist-to-cart transition). | **Medium** (Affects new/unreviewed items). |
| **Frequency in Phase 3** | 193 records (50.0% of relevant corpus) | 56 records (14.5% of relevant corpus) | 44 records (11.4% of relevant corpus) |
| **Support in Survey** | 4 out of 5 eligible respondents (80.0%) | 2 out of 5 eligible respondents (40.0%) | 1 out of 5 eligible respondents (20.0%) |
| **User Impact** | **High** (Shoppers miss out due to sizes selling out). | **High** (Exposes users to return hassle/fit failure). | **Medium** (Causes uncertainty about product look). |
| **Feasibility of AI MVP** | **High** (AI price pattern tracking & inventory trends). | **High** (Cross-brand measurement mapping engine). | **Medium** (Review text parsing & user photo clustering). |
| **Key Assumptions** | Better pricing/inventory visibility accelerates purchase before stock depletion. | Standardizing size guides reduces return fear and boosts checkout. | Authentic visual proof triggers purchase for unreviewed items. |
| **Research Limitations** | Small survey sample size restricts price elasticity modeling. | Small survey sample cannot pinpoint specific category sizing errors. | Cannot identify the volume of customer photos needed to generate trust. |

---

## 4. Final Problem Selection & Rationale

### Selected Final Problem: Price & Purchase Timing Uncertainty

### Why Other Candidates Were Not Selected:
1. **Candidate B (Sizing & Fit Inconsistency):** While size ambiguity is a critical bottleneck at cart addition, it is cited by 40% of survey takers (2 out of 5) compared to **80% (4 out of 5) for price/sale timing**. Price-related timing delay is the highest-volume driver of wishlist stagnation in both public reviews and direct survey data.
2. **Candidate C (Fabric Material & Drape Trust Deficit):** This problem is a secondary trust issue concentrated primarily on newly launched or unreviewed fashion labels. It lacks the universal impact of price timing, which affects all saved products across the board.

---

## 5. Final Problem Statement

* **WHO:** Price-sensitive fashion shoppers on Myntra who use the wishlist as a temporary holding area to manage high-intent items.
* **WHEN:** When they save a desired item to their wishlist but hesitate to purchase it immediately.
* **PAIN:** They experience uncertainty about whether the current price is fair, when the next sale discount or coupon drop will occur, and whether their size will sell out before a price reduction triggers.
* **CURRENT BEHAVIOUR:** Shoppers leave items stagnant in their wishlist for 1–3 months (40.0% of eligible respondents), check competitor platforms (60.0% external search rate), or copy style codes to Ajio/Tata Cliq to search for better prices.
* **CONSEQUENCE:** They experience the **Postponement-Stockout Trap** where their size runs out of stock before the sale price drops, or they abandon Myntra and buy the item on competitor apps.
* **BUSINESS IMPACT:** This directly reduces the **30-Day Wishlist-to-Purchase Conversion Rate** due to permanent wishlist abandonment or competitor leakage.

---

## 6. Target User Segment

### Evidence-Based Behavioural Segment:
**Price-sensitive wishlist users who postpone purchases on saved fashion items to wait for sales, promotional coupons, or salary credits.**
* *Empirical Characteristics:*
  * Save items to wait for sales or coupons (3 out of 5 eligible survey respondents / 60.0%).
  * Cite high price or waiting for sales as their main hesitation barrier (4 out of 5 eligible survey respondents / 80.0%).
  * Leave Myntra to cross-check pricing on external sites (3 out of 5 eligible survey respondents / 60.0%).
  * Experience size stockouts due to delay (Theme 1 in Phase 3 AI Discovery).

### Assumptions That Still Need Validation:
* The exact salary dates that trigger monthly shopping sprees.
* The discount percentage threshold (e.g., 10% vs. 30%) required to activate purchase conversion for wishlisted items.
* The degree of user tolerance for price alerts before opting out of push notifications.

---

## 7. Jobs To Be Done (JTBD)

* **Functional Job:**
  * *When* I save a fashion item to my Myntra wishlist,  
  * *I want to* track price variations and real-time size availability,  
  * *So that* I can buy the product at the best possible discount before it sells out in my size.
* **Emotional Job:**
  * *When* I am waiting for a sale to start,  
  * *I want to* feel confident that I will not lose the product or miss a price drop,  
  * *So that* I do not experience purchase regret or anxiety about missing out.
* **Social Job (Supported by Reddit Fashion Communities in Phase 3):**
  * *When* I am tracking a trending style,  
  * *I want to* secure it before it sells out to others,  
  * *So that* I can maintain my style credibility within my social circle.

---

## 8. Root Cause Analysis

Observed Behaviour: **"Users save products to their wishlist and postpone purchasing."**

```mermaid
graph TD
    A["Observed: Users save items & postpone purchasing"] --> B["Friction 1: Budget Constraint & High Prices"]
    A --> C["Friction 2: Anticipation of Sales & Coupons"]
    A --> D["Friction 3: Lack of On-Platform Price Transparency"]
    
    B --> E["Root Cause: Items priced higher than immediate willingness to pay"]
    C --> F["Root Cause: Myntra's high frequency of flash sales trains users to wait"]
    D --> G["Root Cause: Shoppers check external competitors (Ajio, etc.) for lower prices"]
    
    F --> H["Postponement-Stockout Trap: Size sells out before discount occurs"]
```

### Confirmed / Supported Root Causes:
* **Immediate Price Friction:** Shoppers find the initial listing price too high and delay purchase (80% survey respondents cited price/sale barriers).
* **Expected Price Drops:** Users know Myntra has recurring discount events and coupon drops, incentivizing them to wait (Theme 1 in Phase 3).
* **External Comparison Leaks:** Users leave Myntra because they expect better deals on competitor platforms (60% survey respondents conducting external search).

### Possible Root Causes (Interpretations):
* **Income-paycheck sync:** Shoppers wait for month-end paycheck credits to complete high-value clothing baskets.

### Assumptions:
* Users wait because they find calculating final cart coupon combinations too complex, preferring to wait for direct flat markdown events.

---

## 9. Opportunity Statement

**How might we help price-sensitive wishlist users make better and more timely purchase decisions while they are waiting for a better price?**

> [!WARNING]
> **No Premature Solutions:** To avoid biasing product development, this opportunity statement does not prescribe specific technical solutions (such as price forecasting models, inventory counters, or email push alerts).

---

## 10. Success & Guardrail Metrics

### Primary Metric:
* **30-Day Wishlist-to-Purchase Conversion Rate** (The proportion of users who purchase at least one wishlisted item within 30 days).

### Supporting Metrics (Hypotheses to Validate):
* **Wishlist-to-Cart Conversion Velocity:** The average number of days an item remains wishlisted before being added to the cart.
* **Wishlist Clearance Rate:** The percentage of wishlisted items that are purchased (rather than remaining stagnant or being deleted).
* **On-Platform Comparison Rate:** The frequency of users checking product prices on Myntra compared to leaving the app to check Ajio/competitors.
* **Insight Engagement Rate:** The percentage of users who interact with pricing or stock alerts on saved cards.

### Guardrail Metrics:
* **Return and Exchange Rate:** Ensure that driving faster conversions does not lead to panic-buying and subsequent high return rates.
* **Notification Opt-Out Rate:** Monitor push/in-app alert frequency to ensure it does not cause notification fatigue or app uninstalls.
* **User Sentiment Score:** Track user satisfaction with the wishlist page to verify alerts feel helpful rather than high-pressure.

---

## 11. MVP Design Principles

1. **Evidence-Backed Targeting:** Address the specific price-drop waiting behaviours observed in the target segment.
2. **Predictive Transparency:** Share honest, historical data trends (price drops, stock velocity) rather than artificial, high-pressure countdowns.
3. **Strict Data Integrity:** Never display fake scarcity alerts or synthetic discount predictions; all stock and price metrics must reflect actual real-time inventory databases.
4. **Actionable Insights:** Let users configure custom pricing preferences (e.g., target price alerts) to make insights highly personalized.
5. **On-Platform Competitiveness:** Keep comparison shoppers engaged within Myntra by offering pricing context, reducing leakage to Ajio or other sites.

---

## 12. Remaining Research Gaps & Assumptions

### Remaining Research Gaps:
* **Price Drop Sensitivity:** We do not know the exact percentage discount (e.g. 15% vs. 30%) that triggers immediate purchase for our target segment.
* **Familiarity Effects:** The survey sample is too small to determine if price timing hesitation varies based on brand familiarity (e.g., do users buy known brands faster without waiting?).

### Explicit Assumptions:
* We assume providing price history or stock trends will motivate shoppers to buy earlier rather than inducing purchase anxiety or driving them away.
* We assume shoppers prefer self-serve price target alerts over automated Myntra coupon suggestions.
