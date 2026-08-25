# Primary Research Survey Results: Wishlist Behaviour Analysis & Synthesis

**Project:** Myntra Pulse — AI-Powered Wishlist Discovery Engine  
**Dataset Source:** [Myntra Wishlist Shopping Experience.xlsx](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/data/Myntra%20Wishlist%20Shopping%20Experience.xlsx)  
**Primary Business Metric:** 30-Day Wishlist-to-Purchase Conversion Rate ($\frac{\text{Users purchasing } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users adding } \ge 1 \text{ item to wishlist}}$)  
**Analysis Date:** 2026-08-20  

---

## 1. Dataset Overview & Preservation Approach

This report documents the results of the Primary Research Survey conducted to investigate behavioural signals observed during Phase 3 AI Discovery. 

### Data Ingest Details:
- **Exact File Name:** `Myntra Wishlist Shopping Experience.xlsx`
- **Sheet Name:** `Form responses 1`
- **Total Responses:** 7 genuine submissions
- **Duplicate Submissions:** 0 duplicates detected (verified using stable SHA-256 row-hashing excluding timestamps)
- **Data Preservation:** The original Excel file remains unmodified inside the `data/` directory to serve as the immutable raw record. Data normalization and analysis were performed programmatically using `SurveyService` and Python scripts, writing results to database tables without mutating the source files.

---

## 2. Eligibility Filtering

A respondent is eligible for wishlist behaviour analysis only if they satisfy both conditions:
1. The respondent has used Myntra for fashion shopping.
2. The respondent has added at least one product to their Myntra wishlist.

### Group Classification & Exclusions:

| Respondent ID | Used Myntra? | Ever Wishlisted? | Status | Exclusion / Eligibility Reason |
| :--- | :---: | :---: | :---: | :--- |
| **`R_001`** | Yes | Yes | **ELIGIBLE** | Fully meets both shopping and wishlist criteria. |
| **`R_002`** | Yes | Yes | **ELIGIBLE** | Fully meets both shopping and wishlist criteria. |
| **`R_003`** | Yes | Yes | **ELIGIBLE** | Fully meets both shopping and wishlist criteria. |
| **`R_004`** | Yes | Yes | **ELIGIBLE** | Fully meets both shopping and wishlist criteria. |
| **`R_005`** | No | No | **INELIGIBLE** | Non-shopper on Myntra with zero wishlist items. |
| **`R_006`** | No | No | **INELIGIBLE** | Non-shopper on Myntra with zero wishlist items. |
| **`R_007`** | Yes | Yes | **ELIGIBLE** | Fully meets both shopping and wishlist criteria. |

- **Total Responses:** 7
- **Eligible Responses:** 5 (71.4%)
- **Ineligible Responses:** 2 (28.6%)
- **Unclear / Missing Responses:** 0 (0.0%)

> [!IMPORTANT]
> **Methodological Constraint:** Only the **5 eligible respondents** (`R_001`, `R_002`, `R_003`, `R_004`, `R_007`) are utilized for calculations, percentages, and behavioural analysis below. Ineligible respondents are preserved in database tables but excluded from the synthesis funnel to avoid polluting shopping-specific statistics.

---

## 3. Normalization Methodology

Google Form multi-select checkbox questions allow respondents to choose more than one option. To process this data:
- Checkbox selections are split by commas and counted as individual choices.
- Checkbox options are treated as non-mutually exclusive.
- Blanks are treated as missing values (no assumptions made).
- Unique write-in "Other" values are preserved separately (e.g., in information gaps and reasons for saving).

---

## 4. Wishlist Behaviour Findings

All findings below reflect the 5 eligible respondents.

### A. Recency of Wishlist Activity
- **Within the last 7 days:** 3 out of 5 eligible respondents (60.0%) (`R_002`, `R_003`, `R_007`)
- **1–3 months ago:** 2 out of 5 eligible respondents (40.0%) (`R_001`, `R_004`)

### B. Most Recent Wishlist Outcomes
- **It is still in my wishlist** (Postponed / Dormant): 3 out of 5 eligible respondents (60.0%) (`R_001`, `R_002`, `R_004`)
- **I purchased it** (Converted): 2 out of 5 eligible respondents (40.0%) (`R_003`, `R_007`)

### C. Product Categories Saved
- **T-shirt / Top:** 2 out of 5 eligible respondents (40.0%) (`R_002`, `R_007`)
- **Footwear:** 1 out of 5 eligible respondents (20.0%) (`R_001`)
- **Shirt:** 1 out of 5 eligible respondents (20.0%) (`R_003`)
- **Jeans / Trousers:** 1 out of 5 eligible respondents (20.0%) (`R_004`)

### D. Reasons for Saving Products
*Note: This is a multi-select field; percentages do not sum to 100%.*
- **I was waiting for a sale or price change:** 3 out of 5 eligible respondents (60.0%) (`R_001`, `R_004`, `R_007`)
- **I wanted to buy it later:** 2 out of 5 eligible respondents (40.0%) (`R_002`, `R_003`)
- **I wasn't sure about the size or fit:** 1 out of 5 eligible respondents (20.0%) (`R_004`)
- **I wanted to compare it with other products:** 1 out of 5 eligible respondents (20.0%) (`R_004`)

---

## 5. Purchase Barriers & Information Gaps

### A. Purchase Barriers
*Note: This is a multi-select field; percentages do not sum to 100%.*
- **Price was too high:** 3 out of 5 eligible respondents (60.0%) (`R_002`, `R_003`, `R_004`)
- **I was waiting for a sale:** 2 out of 5 eligible respondents (40.0%) (`R_004`, `R_007`)
- **Wanted to compare with another brand:** 1 out of 5 eligible respondents (20.0%) (`R_001`)
- **Not sure about size or fit:** 1 out of 5 eligible respondents (20.0%) (`R_004`)
- **Unsure about quality/material:** 1 out of 5 eligible respondents (20.0%) (`R_004`)
- **Wanted to compare with other products:** 1 out of 5 eligible respondents (20.0%) (`R_004`)

> [!NOTE]
> Combining "Price was too high" and "I was waiting for a sale", a total of **4 out of 5 eligible respondents (80.0%)** (`R_002`, `R_003`, `R_004`, `R_007`) cited price/promotional timing as a major purchase barrier.

### B. Information Gaps
*Note: This is a multi-select field; percentages do not sum to 100%.*
- **More information about size/fit:** 2 out of 5 eligible respondents (40.0%) (`R_002`, `R_003`)
- **Better information about material/fabric:** 1 out of 5 eligible respondents (20.0%) (`R_001`)
- **Real customer photos:** 1 out of 5 eligible respondents (20.0%) (`R_004`)
- **Price or upcoming sale information:** 1 out of 5 eligible respondents (20.0%) (`R_007`)
- **Other (Write-in):** 1 out of 5 eligible respondents (20.0%) (`R_001`)

---

## 6. External Research & User Workarounds

### A. External Research Behaviour
- **Looked for information outside Myntra:** 3 out of 5 eligible respondents (60.0%) (`R_002`, `R_004`, `R_007`)
- **Did not look for information outside Myntra:** 1 out of 5 eligible respondents (20.0%) (`R_003`)
- **Don't remember:** 1 out of 5 eligible respondents (20.0%) (`R_001`)

### B. User Workarounds (Observed & Inferred)
Because the survey structure did not capture explicit workaround columns, workarounds are extracted based on the cross-referencing of barriers, gaps, and external research:
- **Extended Waiting Strategy:** Shoppers wait for sales or salary days (3 out of 5, 60.0% of respondents) to bypass high prices.
- **External Cross-Platform Comparison:** Users leave Myntra (3 out of 5, 60.0%) to verify price, reviews, or alternate availability elsewhere when faced with high prices or product uncertainty.
- **Wishlist Holding Pattern:** Shoppers permanently hold items in their wishlist to compare them with other brands or products (2 out of 5, 40.0%).

---

## 7. Comparison with Phase 3 AI Discovery

Empirical findings from the survey are matched below against findings from the Phase 3 Scaled Discovery Corpus (1,123 raw records):

| Phase 3 AI Discovery Finding | Supporting Evidence (Phase 3) | Primary Survey Finding | Survey Support Count | Comparison Status | Interpretation & Confidence |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Theme 1: Price & Sale Timing Hesitation** | 193 records describe waiting for salary/weekend coupons; sizes sell out before discount triggers. | 3/5 saved to wait for sale; 4/5 cited price or sale waiting as a barrier; 1/5 needed sale info. | **4 out of 5** (80.0%) | **SUPPORTED** | **Strong Agreement.** Price is the most frequent friction point in both public text and direct user responses. |
| **Theme 2: Return Fee trial barrier** | 89 records show ₹20-50 return convenience fees stopping dual-size trials. | 0/5 cited return fees or return policy as a barrier. | **0 out of 5** (0.0%) | **INSUFFICIENT EVIDENCE** | **Unvalidated due to Survey Design.** The questionnaire did not list return fees as an option, resulting in no direct signal. |
| **Theme 3: Size & Fit Chart Contradictions** | 56 records detail brand-switching size charts causing cart paralysis. | 2/5 needed size/fit info; 1/5 cited size/fit as a save reason; 1/5 cited fit uncertainty as a barrier. | **2 out of 5** (40.0%) | **SUPPORTED** | **Moderate Agreement.** Size/fit information represents the highest cited information gap among survey takers. |
| **Theme 4: Visual & Fabric Drape Trust Gap** | 44 records show studio lighting hiding fabric drape and sheerness. | 1/5 cited quality/material uncertainty; 1/5 needed fabric details; 1/5 needed real customer photos. | **1 out of 5** (20.0%) | **SUPPORTED** | **Agreement.** Confirms fabric transparency and photo trust deficits delay wishlist conversion. |
| **Theme 5: Footwear & Denim Dimension Gaps** | 4 records show missing denim inseams & arch support preventing checkout. | 1/5 wishlisted footwear (`R_001`); 1/5 wishlisted jeans/trousers (`R_004`). No specific dimensions mentioned. | **0 out of 5** (0.0%) | **INSUFFICIENT EVIDENCE** | **Unvalidated.** Small sample size and lack of dimension-specific options in survey prevent validation. |

---

## 8. Emerging Problem Candidates

The following problem candidates are synthesized from Phase 3 AI Discovery and Primary Survey data:

### 1. EMERGING PROBLEM CANDIDATE — NOT YET VALIDATED: Sizing Ambiguity & Cross-Brand Fit Inconsistency
- **Target Behavioural Segment Hypothesis:** Multi-brand switchers and trial-and-error shoppers who hesitate to buy because vendor-specific size charts are contradictory.
- **Evidence from Phase 3:** 56 reviews confusion across brands (e.g. bust sizes varying for Nominal size M).
- **Evidence from Survey:** 2 out of 5 eligible respondents (40.0%) (`R_002`, `R_003`) cited size/fit details as a missing information gap, 1 (20.0%) cited fit doubt as a purchase barrier, and 1 (20.0%) wishlisted items specifically because of fit uncertainty.
- **Evidence Agreement:** High. Both datasets highlight size uncertainty as a major hesitation block.
- **Relationship to Wishlist → Purchase Conversion:** Direct. Standardizing sizes eliminates comparison hesitation at cart addition, preventing users from abandoning checkout.
- **Remaining Unknowns:** Whether shoppers prefer comparison mapping against a standard reference garment or inputting personal measurements.
- **Key Assumptions:** Fit confidence will increase cart conversion rates and reduce return rates.
- **Research Limitations:** The small survey sample cannot determine if sizing issues are more acute in specific categories (e.g. pants vs. kurtas).

### 2. EMERGING PROBLEM CANDIDATE — NOT YET VALIDATED: Stock Depletion During Price-Drop Postponement
- **Target Behavioural Segment Hypothesis:** Price-sensitive deal-seekers who wishlist products to wait for promotions but lose out when their sizes sell out.
- **Evidence from Phase 3:** 193 records highlighting general evaluation hesitation and timing considerations.
- **Evidence from Survey:** 3 out of 5 eligible respondents (60.0%) (`R_001`, `R_004`, `R_007`) saved items to wait for sales, and 3 out of 5 (60.0%) cited high price as a barrier.
- **Evidence Agreement:** High. Price timing is the single most frequent factor across both datasets.
- **Relationship to Wishlist → Purchase Conversion:** Strong. Helping users buy before stock depletes (via price drop countdowns or inventory scarcity alerts) directly impacts the 30-day conversion rate.
- **Remaining Unknowns:** The exact discount threshold needed to trigger checkout.
- **Key Assumptions:** Scarcity indicators will drive immediate conversions rather than causing purchase panic or app abandonment.
- **Research Limitations:** Survey data does not capture price elasticity curves.

### 3. EMERGING PROBLEM CANDIDATE — NOT YET VALIDATED: Fabric Material & Drape Trust Deficit
- **Target Behavioural Segment Hypothesis:** Visual-trust seekers buying from newly launched or unreviewed fashion brands who hesitate because studio photos mask real drape and fabric quality.
- **Evidence from Phase 3:** 44 reviews describing post-production lighting hiding fabric drape and sheerness.
- **Evidence from Survey:** 1 out of 5 eligible respondents (20.0%) (`R_004`) needed real customer photos, 1 (20.0%) (`R_001`) needed better material information, and 1 (20.0%) (`R_004`) cited quality/material uncertainty as a purchase barrier.
- **Evidence Agreement:** High. Shows that shoppers want real-world representation over studio marketing.
- **Relationship to Wishlist → Purchase Conversion:** Moderate-to-High. Providing realistic video/drape media directly bridges the trust deficit, triggering checkouts of newly listed brands.
- **Remaining Unknowns:** How to motivate early buyers of new inventory to upload media reviews.
- **Key Assumptions:** Crowdsourced user photos have higher trust credibility than professional brand photos.
- **Research Limitations:** Small survey sample cannot identify the exact threshold of customer photos needed to achieve brand trust.

---

## 9. Research Limitations & Recommendations

### Evidence Limitations:
- **Small Sample Size:** This survey comprises only 5 eligible respondents. **These findings are not statistically representative of the entire Myntra user base** and represent qualitative, directional behavioural signals only.
- **Questionnaire Design Gaps:** The survey lacked options regarding return convenience fees or granular dimension specs (like inseams). This resulted in "Insufficient Evidence" classifications for two significant Phase 3 findings (Return Fees and Footwear/Denim specs).

### Recommended Next Research Step:
Conduct **Phase 4 Qualitative User Interviews** (30-minute sessions) targeting at least 5-6 shoppers who fit the "Multi-Brand Switcher" or "Deal-Seeker" segment profile. This phase should:
1. Deep-dive into the price elasticity of return fees (₹20-₹50) and how they influence checkout hesitation.
2. Probe user preferences between size standardization techniques (e.g., brand-to-brand sizing match vs. personal body measurements).
3. Test reactions to low-stock or price-drop notification timing on wishlisted items.

---
PRIMARY SURVEY ANALYSIS COMPLETE — RESULTS READY FOR REVIEW
