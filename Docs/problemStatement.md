# MYNTRA PULSE: AI-Powered Wishlist Discovery Engine
## Master Problem Statement & Product Specification

---

## 1. Document Purpose & Overview

This document serves as the **single source of truth** for building **MYNTRA PULSE** (AI-Powered Wishlist Discovery Engine) for the Product Management Growth Graduation Project.

The application must be built as a **real, functional, AI-powered, publicly deployable product**.

### Target Quality Bar
To achieve an **80%+ quality evaluation**, the product must demonstrate excellence in:
- **Product Thinking & Growth Strategy**
- **User Research & Behavioral Discovery**
- **AI Product Architecture & Explainability**
- **Evidence-Based Opportunity Prioritization**
- **Robust Technical Execution & Reliability**
- **Public Deployment Quality**

> [!CAUTION]
> **Anti-Patterns — What the Product Must NOT Be:**
> - A static dashboard, Figma mockup, or click dummy
> - A generic chatbot or simple ChatGPT/LLM wrapper
> - A basic sentiment analyzer, keyword counter, or word cloud
> - A system showing fake AI animations, hardcoded cards, or fabricated metrics/quotes
> - A predetermined problem or solution disguised as AI discovery

---

## 2. Product Context & Business Metric

| Attribute | Specification |
| :--- | :--- |
| **Chosen Product** | **Myntra** |
| **Product Role** | **Growth Product Manager** |
| **Product Name** | **MYNTRA PULSE** |
| **Descriptor** | AI-Powered Wishlist Discovery Engine / Discovery Copilot |
| **Positioning** | *"Turn public fashion-shopping conversations into evidence-backed growth opportunities."* |
| **Audience** | Growth PMs & Product Teams (Internal research/discovery tool, **not** consumer-facing Myntra app) |

### Core Business Objective & Primary Metric
- **Objective:** Increase the percentage of users who purchase at least one item from their wishlist within 30 days of adding it.
- **Primary Business Metric:** **30-Day Wishlist-to-Purchase Conversion**

$$\text{30-Day Conversion Rate} = \frac{\text{Users who purchase } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users who added } \ge 1 \text{ item to wishlist}}$$

> [!IMPORTANT]
> **Assignment Constraint & Data Honesty:**
> - The underlying user problem is **intentionally NOT provided**. The PM must discover it through empirical research.
> - **DO NOT assume the problem or predetermine the solution** before analyzing evidence.
> - Internal Myntra transaction data is unavailable. The engine discovers user behaviors and friction points that *influence* this metric.
> - **Never fabricate** Myntra's actual conversion rate, revenue impact, or purchase uplift.

---

## 3. Core Product Principles & Pipeline

### The Discovery Flow
```mermaid
flowchart TD
    A[Raw Public Evidence] --> B[Observed User Behaviour]
    B --> C[Recurring Pattern]
    C --> D[Barrier / Unmet Need]
    D --> E[User Segment Signal]
    E --> F[Opportunity Area]
    F --> G[Metric Connection]
    G --> H[Deterministic Prioritisation]
    H --> I[Primary Research Handoff 5-6 Interviews]
```

### Distinction of Analytical Concepts
- **Observed Finding:** Directly supported by empirical quotes/records.
- **AI Interpretation:** Structured extraction and synthesis of patterns.
- **Hypothesis:** Plausible behavioral explanation requiring validation.
- **Opportunity:** Strategic area worth addressing to unlock growth.
- **Research Priority:** High-scoring opportunity recommended for primary validation.
- **Final Solution:** **NOT** decided by this engine (decided post-interviews).

---

## 4. End-to-End AI Discovery Pipeline

```mermaid
graph TD
    01[01. Data Sources] --> 02[02. Data Ingestion Preloaded / CSV]
    02 --> 03[03. Data Cleaning & Deduplication]
    03 --> 04[04. Relevance Classification]
    04 --> 05[05. Behaviour Extraction]
    05 --> 06[06. Wishlist Intent Analysis]
    06 --> 07[07. Purchase Journey Analysis]
    07 --> 08[08. Barrier & Uncertainty Extraction]
    08 --> 09[09. Workaround & External Research Analysis]
    09 --> 10[10. Segment Signal Detection]
    10 --> 11[11. Semantic Theme Clustering]
    11 --> 12[12. Opportunity Generation]
    12 --> 13[13. Opportunity Quantification]
    13 --> 14[14. Opportunity Scoring Algorithm]
    14 --> 15[15. Evidence Retrieval & Linkage]
    15 --> 16[16. Confidence & Limitations Assessment]
    16 --> 17[17. Research Prioritisation Handoff]
```

---

## 5. Data Sources & Ingestion

### Supported Source Hierarchy
- **Tier 1 (Core):** Google Play Store reviews, Apple App Store reviews, Reddit discussions (`r/IndianFashionAddicts`, `r/TwoXIndia`, etc.)
- **Tier 2 (High Value):** Fashion and shopping community forums, consumer review boards.
- **Tier 3 (Enrichment):** YouTube comments, fashion influencer discussions, product Q&As.

> [!NOTE]
> **Data Quality > Volume:** A clean, diverse dataset of 500–1,500 real conversations is vastly superior to thousands of low-quality/synthetic records.

### Ingestion Modes & CSV Schema
1. **Mode A:** Preloaded curated research dataset.
2. **Mode B:** Dynamic CSV Upload for evaluator testing.

#### CSV Schema Specification
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `source` | String | **Yes** | e.g., `play_store`, `reddit`, `app_store` |
| `source_url` | String | **Yes** | Direct canonical link to source thread/review |
| `source_date` | Date/ISO | **Yes** | Date when the user post was created |
| `text` | String | **Yes** | Original comment or review text |
| `source_id` | String | Optional | Unique external identifier |
| `rating` | Float/Int | Optional | Star rating (1–5) if applicable |
| `category` | String | Optional | Product category (e.g., Ethnic Wear, Footwear) |
| `metadata` | JSON | Optional | Extra fields (author, upvotes, thread title) |

---

## 6. Analytical Dimensions & Feature Modules

### 1. Relevance Classification
Filters noise from fashion shopping discussions.
- **Labels:** `RELEVANT`, `PARTIALLY RELEVANT`, `IRRELEVANT`, `UNCLEAR`
- **Output:** Label, Confidence Score (0–1), and Reasoning.

### 2. Wishlist Intent Analysis
Determines the psychological intent behind adding items to wishlist:
- *Active Purchase Intent* (immediate intent waiting for trigger)
- *Active Consideration / Shortlisting* (comparing options)
- *Inspiration / Bookmarking / Price Drop Tracking*
- *Uncertain Intent / Social Sharing / Browsing Artifact*

### 3. Purchase Journey Mapping
Locates where friction occurs across 11 journey stages:
`Discovery` $\to$ `Product Consideration` $\to$ `Wishlist/Save` $\to$ `Post-Wishlist Evaluation` $\to$ `Comparison` $\to$ `Purchase Decision` $\to$ `Cart` $\to$ `Checkout` $\to$ `Purchase` / `Postponement` / `Abandonment`.

### 4. Barrier & Uncertainty Discovery
- **Friction Categories:** Fit & sizing doubts, fabric/quality ambiguity, social proof/review trust, price-to-value hesitations, visual styling uncertainty, occasion-readiness.
- **Key Questions Unanswered:** "Will this fit me?", "Does the color match photos?", "Is there a better option?", "Is the return process easy?".

### 5. Workarounds & External Research
Captures external actions taken when Myntra lacks sufficient decision context:
- Leaving to search YouTube try-on hauls, Reddit sizing threads, Instagram tags, or competitor sites.
- Workarounds: Buying 2 sizes to return one, asking WhatsApp friends, saving screenshots.

### 6. Behavioral Segmentation
Discovers behavioral user archetypes without demographic hallucinations:
- e.g., *Comparison-Heavy Shoppers*, *Occasion-Driven Planners*, *High-Uncertainty First-Timers*, *Bargain/Sale Watchers*.

### 7. Semantic Theme Clustering
Groups atomic behavioral observations into coherent problem themes linked to source evidence IDs.

---

## 7. Deterministic Opportunity Scoring Framework

Opportunities are scored via **deterministic code (backend algorithm)** rather than arbitrary LLM output numbers.

$$\text{Opportunity Score} = \sum (\text{Dimension Score} \times \text{Weight})$$

| Dimension | Weight | Description |
| :--- | :---: | :--- |
| **Evidence Strength** | **25%** | Volume, source diversity, independence, consistency of proof |
| **Metric Proximity** | **25%** | Closeness to the 30-day wishlist-to-purchase decision moment |
| **Frequency** | **20%** | Prevalence within relevant conversations in dataset |
| **User Impact** | **15%** | Severity of friction on user decision confidence |
| **Feasibility** | **15%** | Strategic and product addressability |

### Metric Proximity Levels
- **Direct:** Barrier directly intervenes at the post-wishlist decision point.
- **Strong Indirect:** Intervenes during comparison/shortlist evaluation.
- **Moderate Indirect:** Broad product page browsing hesitations.
- **Weak / Unknown:** Unrelated peripheral complaints.

---

## 8. Evidence Traceability & Explainability

The core differentiator of Myntra Pulse is **end-to-end navigability**:

$$\text{Opportunity} \longrightarrow \text{Theme} \longrightarrow \text{Behaviour} \longrightarrow \text{Evidence Excerpt} \longrightarrow \text{Original Source URL}$$

For every insight card or table row, the PM can click through to inspect:
1. Exact excerpt & full source text
2. Source platform and publication date
3. Original external URL
4. Extracted behavioral and barrier annotations
5. System confidence level (`HIGH`, `MEDIUM`, `LOW`, `INSUFFICIENT`)
6. Explicit data limitations (e.g., sample size boundaries, platform biases)

---

## 9. Application UI & Navigation Structure

```
MYNTRA PULSE
├── 1. Discovery Copilot       (Interactive grounded Q&A with dataset citations)
├── 2. Deep Analytics          (Visual behavioral charts: Intent, Barriers, Journey, Segments)
├── 3. Opportunity Landscape   (Ranked, filterable opportunity matrix & detailed breakdowns)
├── 4. Evidence Explorer       (Searchable/filterable database of raw & tagged conversations)
├── 5. Research Priorities     (Handoff guide with hypothesis & interview question prompts)
└── 6. System Workflow         (Interactive architecture visualizer of AI processing stages)
```

### Core Screen Requirements
1. **Discovery Copilot:** Grounded conversational assistant with prompt recommendations, evidence citations, confidence ratings, and limitations.
2. **Deep Analytics:** Key KPI counters (Analyzed, Relevant, Themes, Opportunities) + interactive breakdown charts for Intent, Journey Stage, Barriers, Workarounds, and Segments.
3. **Opportunity Landscape:** Multi-dimensional comparison table with sorting, weighted score breakdowns, and drawer/modal views for granular opportunity cards.
4. **Evidence Explorer:** Multi-facet filtering (by Source, Theme, Barrier, Journey Stage, Confidence) with expandable transcript cards.
5. **Research Priorities:** Clear PM handoff outlining: *What we know from data*, *What remains unknown*, and *Suggested 5–6 interview question focus*.
6. **System Workflow:** Clear diagram showing data ingestion through to opportunity prioritisation.

---

## 10. Technical Architecture & Tech Stack

```mermaid
graph LR
    subgraph Frontend["Frontend (Vercel)"]
        A[Next.js 14 / React]
        B[TypeScript]
        C[Tailwind CSS]
        D[Lucide Icons + Charts]
    end

    subgraph Backend["Backend (Railway)"]
        E[FastAPI / Python]
        F[AI Service Abstraction Layer]
        G[Deterministic Scorer]
        H[Data Ingestion & Cleaner]
    end

    subgraph Database["Storage"]
        I[(PostgreSQL / Supabase)]
    end

    subgraph AI["AI Providers"]
        J[Google Gemini API / OpenAI]
    end

    Frontend <-->|REST API| Backend
    Backend <--> Database
    Backend <--> AI
```

### Core API Endpoints
- `POST /api/datasets/upload` — Upload and validate custom CSV datasets
- `GET /api/datasets` & `GET /api/datasets/{id}` — Manage datasets
- `POST /api/datasets/{id}/analyze` — Trigger async AI extraction & clustering
- `GET /api/analysis/{id}/status` — Poll async pipeline job status
- `GET /api/insights/overview` — Aggregated metrics and KPI counters
- `GET /api/insights/intent` | `barriers` | `journey` | `segments` | `themes` — Breakdown data
- `GET /api/opportunities` & `GET /api/opportunities/{id}` — Ranked opportunities & score breakdowns
- `GET /api/evidence` — Filterable evidence database
- `GET /api/research-priorities` — Formatted interview handoff specs
- `POST /api/copilot/query` — Grounded Q&A against stored analysis

---

## 11. Security, Reliability & Guardrails

1. **API Key Protection:** LLM provider keys remain strictly server-side in backend environment variables (`.env`). Never exposed to browser clients.
2. **Hallucination Prevention:** The LLM is restricted to strictly analyze ingested evidence. If evidence is lacking, it returns `"Insufficient evidence"` rather than fabricating claims.
3. **Provider Resilience:** Graceful fallbacks and error states for rate limits, API timeouts, or malformed JSON responses.
4. **Asynchronous Execution:** Background task handling for large dataset parsing with visible state progression (`QUEUED` $\to$ `PROCESSING` $\to$ `COMPLETED` $\to$ `FAILED`).

---

## 12. Definition of Done (Checklist)

- [ ] **Data Pipeline:** Ingests real public data (Play Store, App Store, Reddit) + CSV upload support with schema validation.
- [ ] **AI Extraction:** Accurately classifies relevance, intent, journey stage, barriers, uncertainties, workarounds, and segments.
- [ ] **Semantic Clustering:** Aggregates granular insights into coherent opportunity themes.
- [ ] **Deterministic Scoring:** Computes transparent opportunity scores (0–100) using weighted backend logic.
- [ ] **Traceability:** Full navigation from Opportunity $\to$ Theme $\to$ Behaviour $\to$ Evidence snippet $\to$ Source URL.
- [ ] **Discovery Copilot:** Interactive, dataset-grounded conversational agent with citations.
- [ ] **Deep Analytics & Landscape:** Interactive, responsive visual UI for all 6 core navigation views.
- [ ] **Honesty & Integrity:** Zero fabricated metrics, zero fake Myntra data, and clear separation between findings and hypotheses.
- [ ] **Research Handoff:** Formatted guidance for 5–6 primary user validation interviews.
- [ ] **Public Deployment:** Frontend deployed on Vercel, Backend deployed on Railway with connected database.
