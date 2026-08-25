# Primary Research Data Guide: Google Forms Ingestion & Analysis Protocol

**Project:** Myntra Pulse — AI-Powered Wishlist Discovery Engine  
**Module:** Primary User Research (Google Forms Survey Ingestion & Synthesis)  
**Primary Business Metric:** 30-Day Wishlist-to-Purchase Conversion Rate ($\frac{\text{Users purchasing } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users adding } \ge 1 \text{ item to wishlist}}$)  
**Current Status:** **Ingestion Infrastructure Ready — Awaiting Real Google Form Export**

---

## 1. Overview & Data Integrity Rules

This guide explains how to import and analyze real Google Form survey responses when collection completes.

> [!IMPORTANT]
> **Data Integrity Principles:**
> 1. **Zero Synthetic / Placeholder Data:** No fake survey responses, simulated percentages, or placeholder respondents exist in the production database.
> 2. **Immutable Raw Storage:** Every uploaded survey row is stored unedited in `raw_survey_responses` with timestamp and original column mappings.
> 3. **Deterministic Deduplication:** Responses are hashed using SHA-256 (excluding timestamps) to identify and flag duplicate submissions without deleting raw data.
> 4. **Eligibility Filtering:** Non-shoppers or zero-wishlist users are categorized as `is_eligible = False` and excluded from downstream hesitation statistics.
> 5. **Strict No-Premature-Solution Rule:** The survey analysis does not select the final problem or propose an MVP.

---

## 2. Supported Google Form Question Mappings

The ingestion engine uses fuzzy key-matching to accommodate flexible question text exported from Google Forms:

| Dimension | Typical Google Form Question Header | Normalized Field in `NormalizedSurveyResponse` | Multi-Select Parsing |
| :--- | :--- | :--- | :---: |
| **Eligibility** | *"How often do you shop on Myntra?"* | `shopping_frequency` $\to$ `is_eligible` | Single choice |
| **Wishlist Scale** | *"Approximately how many items are in your Wishlist?"* | `wishlist_item_count` $\to$ `is_eligible` | Single choice |
| **Recency** | *"When was the last time you saved an item?"* | `recency_of_activity` | Single choice |
| **Outcome** | *"What happened to the last item you wishlisted?"* | `recent_item_outcome` | Single choice |
| **Product Category** | *"What category of fashion item was it?"* | `product_category` | Single choice |
| **Saving Reasons** | *"Why did you add it to your wishlist?"* | `reasons_for_saving` | ✅ Comma-separated list |
| **Hesitation Barriers**| *"What stopped or delayed you from buying?"* | `hesitation_reasons` | ✅ Comma-separated list |
| **Information Gaps** | *"What information was missing or unclear?"* | `missing_information` | ✅ Comma-separated list |
| **External Research** | *"Did you leave Myntra to check external sources?"* | `external_sources_used` | ✅ Comma-separated list |
| **Workarounds** | *"What workaround did you use to manage risk?"* | `actions_workarounds` | ✅ Comma-separated list |
| **Qualitative Notes** | *"Any other comments on your wishlist experience?"* | `unfiltered_comments` | Free-text string |
| **Interview Opt-in** | *"Would you be open to a 30-min interview?"* | `interview_willingness` | Boolean |
| **Contact Info** | *"Email address or phone number (optional)"* | `contact_info` | String |

---

## 3. Step-by-Step Instructions to Ingest Google Form Export

### Step 1: Export Responses from Google Forms
1. Open your Google Form.
2. Navigate to the **Responses** tab.
3. Click the green **Spreadsheets icon** ("View in Sheets") or click the three dots $\to$ **Download responses (.csv)**.
4. Save the file locally as `myntra_survey_responses.csv` or `myntra_survey_responses.xlsx`.

---

### Step 2: Upload File to Myntra Pulse Engine

You can upload the export file using either the REST API or cURL / Python:

#### Option A: Using cURL / HTTP POST
```bash
curl -X POST "http://localhost:8000/api/v1/survey/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@path/to/myntra_survey_responses.csv"
```

#### Option B: Using Swagger UI
1. Start the backend: `uvicorn app.main:app --reload`
2. Open `http://localhost:8000/docs` in your browser.
3. Locate `POST /api/v1/survey/upload`.
4. Click **Try it out**, attach your `.csv` or `.xlsx` file, and click **Execute**.

---

## 4. Viewing Real Survey Analysis & Distributions

Once responses are imported, query the actual computed aggregations:

### API Endpoint: `GET /api/v1/survey/summary`

```bash
curl -X GET "http://localhost:8000/api/v1/survey/summary"
```

### Calculated Metrics Generated from Real Data:
- **Total Submissions & Eligibility Breakdown:**
  - `total_responses_received`
  - `eligible_responses_count`
  - `ineligible_responses_count`
  - `duplicate_submissions_count`
- **Wishlist Outcome Breakdown:**
  - `Purchased` vs `Postponed / Still in wishlist` vs `Abandoned` vs `Bought elsewhere`
- **Ranked Hesitation Barriers:**
  - Frequency and percentage of respondents citing return fee friction, cross-brand sizing contradictions, sale price waiting, or missing photo reviews.
- **Ranked Workarounds:**
  - Frequency of dual-size ordering, offline mall visits, or YouTube try-on research.
- **Interview Willingness Cohort:**
  - List of eligible respondents willing to participate in Phase 4 qualitative interviews.

---

## 5. Synthesis Framework: Phase 3 AI Discovery vs Primary Survey

### API Endpoint: `GET /api/v1/survey/synthesis`

The synthesis framework compares empirical signals from the **Phase 3 Scaled Discovery Corpus (1,123 raw records)** against the **Primary Google Form Survey Data**:

| Phase 3 Discovery Signal | Primary Research Hypothesis | Synthesis Classification (Populated After Survey Upload) |
| :--- | :--- | :---: |
| **Price & Sale Timing** (193 records) | Stockout fear while waiting for sales drives major 30-day conversion loss. | `Supported` / `Partially Supported` / `Contradicted` |
| **Return Fee Safety Net** (89 records) | Fixed return fees create loss aversion that halts trial workarounds. | `Supported` / `Partially Supported` / `Contradicted` |
| **Size & Fit Standardization** (56 records) | Contradictory size tables cause comparison paralysis at cart addition. | `Supported` / `Partially Supported` / `Contradicted` |
| **Visual / Fabric Confidence** (44 records) | Studio photos vs real drape gap delays checkout for newly listed brands. | `Supported` / `Partially Supported` / `Contradicted` |

---

## 6. Pre-Upload Status Verification

Before you upload the real Google Form file, all survey endpoints return explicit `Awaiting Real Google Form Survey Data` notices:

```json
{
  "status": "Awaiting Real Google Form Survey Data (0 responses in database)",
  "total_responses_received": 0,
  "eligible_responses_count": 0,
  "ineligible_responses_count": 0,
  "duplicate_submissions_count": 0
}
```

No synthetic numbers or placeholder records are ever injected.
