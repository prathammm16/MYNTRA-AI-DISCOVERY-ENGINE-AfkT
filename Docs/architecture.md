# MYNTRA PULSE: AI-Powered Wishlist Discovery Engine
## System Architecture & Technical Specification

---

## 1. Architecture Overview

**MYNTRA PULSE** is an evidence-grounded AI Product Discovery Engine designed for Growth Product Managers. It ingests authentic, unstructured public fashion-shopping discussions (Google Play Store reviews, Apple App Store feedback, Reddit threads from `r/IndianFashionAddicts` and `r/TwoXIndia`) and transforms them into an auditable, prioritized Opportunity Landscape.

The system connects qualitative user friction directly to Myntra's primary business outcome: **30-Day Wishlist-to-Purchase Conversion**, without jumping to premature feature ideas or fabricating statistics.

```mermaid
flowchart LR
    A[Public User Evidence] --> B[Raw Evidence Immutability]
    B --> C[Data Cleaning & Normalization]
    C --> D[AI Behavioural Extraction]
    D --> E[Semantic Theme Discovery]
    E --> F[Metric Tree Decomposition]
    F --> G[Deterministic Opportunity Scorer]
    G --> H[Primary Research Handoff 5-6 User Interviews]
```

---

## 2. Design Principles

1. **Evidence > Assumptions:** The engine discovers user behaviors, friction points, and unmet needs rather than validating pre-assumed problems or predetermined solutions.
2. **Behavior > Sentiment:** Analysis focuses on what users *do* (revisiting, shortlisting, comparing 3 items, searching YouTube try-on hauls, ordering 2 sizes to return 1) rather than generic positive/negative review sentiment.
3. **Traceability > AI Magic:** Every insight, theme, and opportunity preserves a strict database foreign-key link to exact quotes and verified canonical source URLs ($\text{Opportunity} \to \text{Theme} \to \text{Behavior} \to \text{Evidence Excerpt} \to \text{Source URL}$).
4. **Product Reasoning > Dashboard Complexity:** The interface prioritizes analytical clarity, metric decomposition, and transparent trade-offs over shallow decorative charts.
5. **Functional Reliability > Over-Engineering:** A lean, monolithic FastAPI backend with PostgreSQL and structured Gemini JSON outputs provides maximum reliability without vector database or microservice bloat.
6. **Epistemological Separation:** Explicit UI badges and data schemas separate *Empirical Observations* (raw quotes), *AI Inferences* (extracted patterns), *PM Hypotheses* (assumptions), *Opportunity Areas*, and *Validated Findings*.

---

## 3. System Architecture Diagram

```mermaid
graph TB
    subgraph Client["Client Tier (Vercel)"]
        UI["Next.js 14 Web Application<br/>(React, TypeScript, Tailwind CSS)"]
        State["Client State & Server Cache<br/>(Zustand + TanStack Query)"]
        UI <--> State
    end

    subgraph Server["Application Tier (Railway)"]
        FastAPI["FastAPI Monolithic Server<br/>(Python 3.11, Uvicorn)"]
        
        subgraph Services["Core Modular Services"]
            IngestService["Ingestion & Validation Service"]
            CleanService["Cleaner & SHA-256 Dedup Service"]
            ExtractService["AI Behavioral Extraction Service"]
            ThemeService["Semantic Clustering & Theme Service"]
            MetricService["Metric Decomposition & Scoring Engine"]
            HandoffService["Research Handoff Service"]
            CopilotService["Grounded Copilot RAG Agent"]
        end
        
        FastAPI --> IngestService
        FastAPI --> CleanService
        FastAPI --> ExtractService
        FastAPI --> ThemeService
        FastAPI --> MetricService
        FastAPI --> HandoffService
        FastAPI --> CopilotService
    end

    subgraph DataTier["Data Tier (Railway)"]
        Postgres[(PostgreSQL Relational Database)]
    end

    subgraph AITier["AI Foundation Tier"]
        Gemini["Google Gemini 1.5/2.0 Flash<br/>(Structured Pydantic JSON Mode)"]
    end

    Client <-->|HTTPS / JSON REST API| FastAPI
    Services <-->|Async SQLAlchemy 2.0| Postgres
    ExtractService <-->|Server-Side API Key| Gemini
    ThemeService <-->|Server-Side API Key| Gemini
    CopilotService <-->|Server-Side API Key| Gemini
```

---

## 4. Component Responsibilities

| Component | Technology | Primary Responsibilities |
| :--- | :--- | :--- |
| **Frontend Application** | Next.js 14, TypeScript, Tailwind CSS | Delivers the 5 core analytical views, renders metric trees, handles faceted evidence filtering, displays opportunity comparison matrices, and hosts the grounded Copilot. |
| **Backend REST API** | FastAPI (Python 3.11) | Validates incoming payloads, manages async task lifecycles, runs deterministic scoring algorithms, and handles secure LLM orchestration. |
| **Database** | PostgreSQL 15+ | Stores raw evidence, normalized records, behavioral extraction entities, theme mappings, opportunities, and deterministic score breakdowns. |
| **AI Extraction Layer** | Google Gemini (1.5/2.0 Flash) | Executes batched structured extraction (Pydantic JSON schema) for relevance, intent, journey stages, barriers, uncertainties, workarounds, and thematic summaries. |
| **Deterministic Scorer** | Pure Python Engine | Calculates opportunity scores (0–100) using transparent, reproducible mathematical weights separating empirical data signals from PM hypothesis assumptions. |

---

## 5. Data Architecture & Multi-Stage Evidence Lifecycle

The data pipeline guarantees data integrity by separating evidence into **3 distinct physical and logical states**:

```mermaid
flowchart LR
    S1[1. RAW EVIDENCE<br/>Immutable Source Text + Verified URLs] --> S2[2. NORMALIZED EVIDENCE<br/>Cleaned Text + SHA-256 Dedup + Relevance]
    S2 --> S3[3. ANALYZED EVIDENCE<br/>Multi-Field Behavioral Extractions]
    S3 --> S4[4. SYNTHESIZED THEMES & OPPORTUNITIES<br/>Clustered Problem Areas + Traceability Map]
```

### 1. Raw Evidence (Immutable)
- Stores unedited external post text, canonical source URLs, original publication dates, ratings, and external IDs.
- **Rule:** Never modified, overwritten, or truncated by AI outputs.

### 2. Normalized Evidence (Standardized)
- Strips Byte Order Marks (BOM), normalizes whitespace, detects language, and computes SHA-256 hashes to flag duplicate records (`is_duplicate = TRUE`).
- Stores AI Relevance classification (`RELEVANT`, `PARTIALLY_RELEVANT`, `IRRELEVANT`, `UNCLEAR`) with confidence and reasoning.

### 3. Analyzed Evidence (Structured Behavioral Extraction)
- Contains structured behavioral fields extracted only when supported by evidence:
  - `user_context` (User type, category, occasion)
  - `wishlist_intent` (`ACTIVE_PURCHASE_INTENT`, `SHORTLISTING_COMPARISON`, `BOOKMARKING_INSPIRATION`, `UNKNOWN_OR_UNCLEAR`)
  - `desired_outcome` (What the user was attempting to achieve)
  - `barrier` (Specific obstacle preventing purchase or progress)
  - `root_cause` (Underlying structural reason for barrier)
  - `remaining_uncertainty` (Unanswered questions: e.g. sizing, fabric, return friction)
  - `external_workaround` (Actions taken outside Myntra: YouTube reviews, Reddit threads)
  - `journey_stage` (Location in the 11-stage purchase journey)
  - `confidence_score` (0.00 to 1.00)
- **Fallback States:** Explicitly stores `"Unknown"`, `"Not Mentioned"`, or `"Insufficient Evidence"` when data lacks signal.

---

## 6. Database Schema (PostgreSQL Relational DDL)

```sql
-- 1. Datasets Table
CREATE TABLE datasets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    source_types TEXT[] NOT NULL, -- ['play_store', 'reddit', 'app_store']
    description TEXT,
    is_demo BOOLEAN DEFAULT FALSE,
    total_records INTEGER DEFAULT 0,
    processed_records INTEGER DEFAULT 0,
    relevant_records INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'PENDING', -- 'PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Raw Evidence (Immutable Source)
CREATE TABLE raw_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
    source_platform VARCHAR(100) NOT NULL, -- 'play_store', 'app_store', 'reddit', 'forum'
    source_id VARCHAR(255),
    source_url TEXT NOT NULL,
    source_date DATE,
    collection_date DATE DEFAULT CURRENT_DATE,
    raw_text TEXT NOT NULL,
    rating NUMERIC(2,1),
    category VARCHAR(100),
    author VARCHAR(255),
    metadata JSONB DEFAULT '{}',
    is_demo BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX idx_raw_evidence_dataset ON raw_evidence(dataset_id);

-- 3. Normalized Evidence (Cleaned & Relevance)
CREATE TABLE normalized_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    raw_evidence_id UUID UNIQUE NOT NULL REFERENCES raw_evidence(id) ON DELETE CASCADE,
    dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
    normalized_text TEXT NOT NULL,
    text_hash VARCHAR(64) NOT NULL, -- SHA-256
    is_duplicate BOOLEAN DEFAULT FALSE,
    relevance_label VARCHAR(50) NOT NULL, -- 'RELEVANT', 'PARTIALLY_RELEVANT', 'IRRELEVANT', 'UNCLEAR'
    relevance_confidence NUMERIC(3,2) NOT NULL,
    relevance_reasoning TEXT,
    language VARCHAR(10) DEFAULT 'en',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX idx_norm_relevance ON normalized_evidence(relevance_label);
CREATE INDEX idx_norm_hash ON normalized_evidence(text_hash);

-- 4. Analyzed Evidence (Behavioral Extractions)
CREATE TABLE analyzed_evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    normalized_evidence_id UUID UNIQUE NOT NULL REFERENCES normalized_evidence(id) ON DELETE CASCADE,
    dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
    user_context VARCHAR(255),
    shopping_category VARCHAR(100),
    wishlist_intent VARCHAR(100) NOT NULL, -- 'ACTIVE_PURCHASE_INTENT', 'SHORTLISTING_COMPARISON', 'BOOKMARKING_INSPIRATION', 'UNKNOWN_OR_UNCLEAR'
    desired_outcome TEXT,
    primary_barrier TEXT,
    barrier_category VARCHAR(100), -- 'FIT_SIZE_UNCERTAINTY', 'QUALITY_MATERIAL_DOUBT', 'PRICE_VALUE_HESITATION', 'SOCIAL_PROOF_TRUST', 'WORKAROUND_SEARCH'
    root_cause TEXT,
    remaining_uncertainty TEXT,
    external_workaround TEXT, -- 'YOUTUBE_TRY_ON', 'REDDIT_THREAD', 'ORDER_MULTIPLE_SIZES', 'NONE_DETECTED'
    journey_stage VARCHAR(100) NOT NULL, -- 'DISCOVERY', 'CONSIDERATION', 'WISHLIST_ADD', 'POST_WISHLIST_EVALUATION', 'COMPARISON', 'DECISION', 'CART', 'CHECKOUT', 'POSTPONEMENT', 'ABANDONMENT'
    confidence NUMERIC(3,2) NOT NULL,
    evidence_limitations TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 5. Themes (Semantic Clusters)
CREATE TABLE themes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
    theme_key VARCHAR(100) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    primary_barrier_category VARCHAR(100) NOT NULL,
    evidence_count INTEGER DEFAULT 0,
    source_diversity_count INTEGER DEFAULT 0,
    confidence_level VARCHAR(50) DEFAULT 'MEDIUM',
    limitations TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 6. Theme Evidence Mapping (Traceability Junction Table)
CREATE TABLE theme_evidence_map (
    theme_id UUID NOT NULL REFERENCES themes(id) ON DELETE CASCADE,
    analyzed_evidence_id UUID NOT NULL REFERENCES analyzed_evidence(id) ON DELETE CASCADE,
    PRIMARY KEY (theme_id, analyzed_evidence_id)
);

-- 7. Opportunities Table
CREATE TABLE opportunities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id UUID NOT NULL REFERENCES datasets(id) ON DELETE CASCADE,
    theme_id UUID REFERENCES themes(id) ON DELETE SET NULL,
    rank INTEGER,
    title VARCHAR(255) NOT NULL,
    observed_behaviour TEXT NOT NULL,
    identified_barrier TEXT NOT NULL,
    unmet_need TEXT NOT NULL,
    opportunity_description TEXT NOT NULL,
    target_segment VARCHAR(255) NOT NULL,
    affected_product_outcome VARCHAR(255) NOT NULL,
    metric_connection_type VARCHAR(50) NOT NULL, -- 'DIRECT', 'STRONG_INDIRECT', 'MODERATE_INDIRECT', 'WEAK'
    potential_metric_influence_rationale TEXT NOT NULL,
    confidence_level VARCHAR(50) NOT NULL,
    known_evidence_summary TEXT NOT NULL,
    critical_unknowns TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 8. Opportunity Scores Table (Deterministic Breakdown)
CREATE TABLE opportunity_scores (
    opportunity_id UUID PRIMARY KEY REFERENCES opportunities(id) ON DELETE CASCADE,
    evidence_strength_score NUMERIC(5,2) NOT NULL, -- Weight: 25% (Data-Derived)
    metric_proximity_score NUMERIC(5,2) NOT NULL,   -- Weight: 25% (Data-Derived)
    frequency_score NUMERIC(5,2) NOT NULL,          -- Weight: 20% (Data-Derived)
    user_impact_score NUMERIC(5,2) NOT NULL,        -- Weight: 15% (PM Hypothesis)
    feasibility_score NUMERIC(5,2) NOT NULL,        -- Weight: 15% (PM Hypothesis)
    final_opportunity_score NUMERIC(5,2) NOT NULL,  -- 0.00 to 100.00
    score_calculation_explanation JSONB NOT NULL
);

-- 9. Primary Research Handoff Table
CREATE TABLE research_handoffs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    opportunity_id UUID UNIQUE NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    target_interview_segment VARCHAR(255) NOT NULL,
    what_public_evidence_suggests TEXT NOT NULL,
    what_remains_unknown TEXT NOT NULL,
    behavioral_hypotheses_to_validate TEXT[] NOT NULL,
    suggested_interview_questions TEXT[] NOT NULL,
    disconfirming_probes TEXT[] NOT NULL,
    falsification_criteria TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 7. AI Processing Architecture (Lean 5-Stage Pipeline)

```mermaid
sequenceDiagram
    autonumber
    actor User as Growth PM / Evaluator
    participant API as FastAPI Router
    participant Worker as Background Task Worker
    participant DB as PostgreSQL Database
    participant LLM as Google Gemini (JSON Mode)

    User->>API: POST /api/v1/datasets/{id}/analyze
    API->>DB: Set dataset status = 'PROCESSING'
    API-->>User: 202 Accepted (Job Enqueued)

    Worker->>DB: Fetch Raw Records
    Note over Worker: Stage 1: Clean text, compute SHA-256, tag duplicates
    Worker->>DB: Insert into normalized_evidence

    Note over Worker,LLM: Stage 2: Relevance & Behavioral Extraction
    Worker->>LLM: Batch payload (<= 25 items) with Pydantic JSON schema
    LLM-->>Worker: Structured extractions (Intent, Barriers, Uncertainties, Workarounds)
    Worker->>DB: Insert into analyzed_evidence

    Note over Worker,LLM: Stage 3: Semantic Theming & Mapping
    Worker->>LLM: Cluster recurring barriers & extract thematic summaries
    LLM-->>Worker: Thematic clusters with titles & descriptions
    Worker->>DB: Insert into themes & theme_evidence_map

    Note over Worker: Stage 4: Opportunity Synthesis & Deterministic Scoring
    Worker->>Worker: Run Python Scorer (0.25*ES + 0.25*MP + 0.20*FR + 0.15*UI + 0.15*FE)
    Worker->>DB: Insert opportunities, opportunity_scores

    Note over Worker,LLM: Stage 5: Primary Research Handoff Generation
    Worker->>LLM: Generate interview questions & disconfirming probes
    LLM-->>Worker: Structured Research Handoff Specs
    Worker->>DB: Insert into research_handoffs & set dataset status = 'COMPLETED'

    User->>API: GET /api/v1/analysis/{id}/status
    API-->>User: 200 OK (Status: COMPLETED, Progress: 100%)
```

---

## 8. Evidence Traceability Model

Traceability is mathematically and relationally guaranteed. Every insight card or opportunity in the UI provides direct navigational click-through down to the original external source post:

```mermaid
flowchart TD
    O[Opportunity Card: 'Cross-Brand Size Calibration Friction'] -->|Foreign Key: theme_id| T[Theme: 'THEME_SIZE_CONSISTENCY_GAP']
    T -->|Relational Junction: theme_evidence_map| A[Analyzed Evidence Record #142]
    A -->|Foreign Key: normalized_evidence_id| N[Normalized Evidence #142]
    N -->|Foreign Key: raw_evidence_id| R[Raw Evidence #142]
    R -->|Clickable Canonical Link| S[External Source URL: 'reddit.com/r/IndianFashionAddicts/comments/...']
```

### Traceability Payload Structure
```json
{
  "opportunity_id": "8f3b...",
  "theme_id": "4e1a...",
  "evidence_count": 42,
  "source_breakdown": {
    "play_store": 18,
    "reddit": 16,
    "app_store": 8
  },
  "sample_evidence": [
    {
      "evidence_id": "e_104",
      "source_platform": "reddit",
      "source_url": "https://reddit.com/r/IndianFashionAddicts/comments/...",
      "source_date": "2024-02-14",
      "raw_text": "I saved three different kurtas in my wishlist for my sister's wedding, but I had no idea which brand's Medium would actually fit me. Ended up ordering nothing and went to Fabindia offline.",
      "extracted_barrier": "Cross-brand sizing inconsistency leading to decision paralysis",
      "extracted_workaround": "Abandoned online cart and purchased in offline retail store",
      "journey_stage": "POST_WISHLIST_EVALUATION"
    }
  ]
}
```

---

## 9. Theme Discovery Architecture

Themes are synthesized clusters of recurring friction points, not assumed hypotheses.
- **Clustering Rule:** An opportunity theme is formed only when supported by $\ge 3$ distinct evidence items. Outlier records ($N < 3$) are tagged `UNCLUSTERED_OBSERVATION` to prevent single-comment bias.
- **Thematic Categories:**
  1. *Reasons for Wishlisting & Intent Ambiguity*
  2. *Purchase Barriers & Uncertainty Friction*
  3. *External Research & Dropout Workarounds*
  4. *Shortlist Comparison & Choice Overload*
  5. *Journey Drop-off Friction*

---

## 10. Metric Decomposition Architecture

To ensure rigorous **Data & Metrics Orientation**, the architecture decomposes the primary metric into measurable product outcomes and user behaviors:

$$\text{Primary Metric: 30-Day Wishlist-to-Purchase Conversion} = \frac{\text{Users purchasing } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users adding } \ge 1 \text{ item to wishlist}}$$

```mermaid
graph TD
    PM["Primary Business Metric:<br/>30-Day Wishlist-to-Purchase Conversion Rate"]
    
    PM --> PO1["Product Outcome 1: Wishlist Revisit & Re-engagement Rate<br/>(% users returning to saved items within 14 days)"]
    PM --> PO2["Product Outcome 2: Shortlist Evaluation Efficiency<br/>(Time & sessions spent evaluating saved items)"]
    PM --> PO3["Product Outcome 3: Decision Confidence Progression Rate<br/>(% wishlisted items moved to cart vs abandoned)"]
    
    PO1 --> UB1["User Behavior: Revisit & Timing Triggers<br/>(Revisiting on price drop, restock, or occasion proximity)"]
    PO2 --> UB2["User Behavior: Cross-Product Comparison<br/>(Evaluating 3-5 saved items on size, fabric, rating)"]
    PO3 --> UB3["User Behavior: Uncertainty Resolution<br/>(Checking customer photos, size charts, return ease)"]
    
    UB1 --> BR1["Identified Friction: Notification blindness, out-of-stock expiry"]
    UB2 --> BR2["Identified Friction: Sizing ambiguity across brands, review mistrust"]
    UB3 --> BR3["Identified Friction: Fabric texture doubts, fear of return hassle"]
```

### Potential Metric Influence Rule
- System labels impact as **"Potential Metric Influence"** (never "Expected Conversion Uplift" without empirical A/B test data).

---

## 11. Opportunity Scoring Architecture

Scoring is executed deterministically in backend Python code to eliminate arbitrary LLM score hallucinations.

$$\text{Score} = \underbrace{(0.25 \times \text{ES}) + (0.25 \times \text{MP}) + (0.20 \times \text{FR})}_{\text{Data-Derived Components (70%)}} + \underbrace{(0.15 \times \text{UI}) + (0.15 \times \text{FE})}_{\text{PM Hypothesis Components (30%)}}$$

```mermaid
graph LR
    subgraph DataDerived["Data-Derived Components (70% Weight)"]
        ES["Evidence Strength (25%)<br/>Volume + Source Diversity (Cap 65 if single source)"]
        MP["Metric Proximity (25%)<br/>Rule mapping: DIRECT (95), STRONG_INDIRECT (80), MODERATE (60)"]
        FR["Frequency (20%)<br/>min(100, (Theme Count / Total Relevant) * 100 * 2.5)"]
    end
    
    subgraph PMHypothesis["PM Hypothesis Components (30% Weight)"]
        UI["User Impact (15%)<br/>BLOCKER (95), HIGH (80), MODERATE (60), LOW (35)"]
        FE["Product Feasibility (15%)<br/>UX/Discovery (85-95) vs Logistics/Supply-Chain (40-60)"]
    end

    DataDerived --> Score["Deterministic Opportunity Score (0-100)"]
    PMHypothesis --> Score
```

---

## 12. Primary Research Handoff Architecture

The engine bridges AI discovery to primary user research by automatically generating interview guides for the top-ranked opportunities.

```
Research Handoff Output Specification:
├── 1. Problem Space Title & Rank
├── 2. Target Behavioral Segment (e.g. Comparison-heavy festive shoppers)
├── 3. What Public Evidence Proves (Known facts backed by N quotes)
├── 4. Critical Unknowns (What public data cannot determine)
├── 5. Behavioral Hypotheses to Validate
├── 6. Suggested Primary Interview Questions (Open-ended discovery probes)
├── 7. Disconfirming Probes (Targeted questions to test if the problem is NOT critical)
└── 8. Falsification Criteria (What specific user answer would disprove this hypothesis?)
```

---

## 13. API Architecture (REST Endpoints)

| Method | Route | Description | Request / Query | Response DTO |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/datasets/upload` | Upload custom research CSV | `multipart/form-data` | `DatasetSummaryDTO` |
| `GET` | `/api/v1/datasets` | List available datasets (Preloaded & Custom) | None | `List[DatasetSummaryDTO]` |
| `POST` | `/api/v1/datasets/{id}/analyze` | Trigger 5-stage async AI analysis pipeline | Path: `id` | `JobTriggerResponseDTO` |
| `GET` | `/api/v1/analysis/{id}/status` | Real-time analysis status & progress | Path: `id` | `JobStatusDTO` |
| `GET` | `/api/v1/insights/overview` | Primary metric, dataset KPIs, top findings | `dataset_id` | `OverviewKPIsDTO` |
| `GET` | `/api/v1/insights/behavior` | Intent distribution, journey funnel, barriers | `dataset_id` | `BehaviorAnalyticsDTO` |
| `GET` | `/api/v1/opportunities` | Ranked opportunities with score breakdowns | `dataset_id, sort_by` | `List[OpportunityDTO]` |
| `GET` | `/api/v1/opportunities/{id}` | Detailed opportunity view with evidence graph | Path: `id` | `OpportunityDetailDTO` |
| `GET` | `/api/v1/evidence` | Faceted filter across raw/analyzed evidence | `dataset_id, theme_id, source, stage` | `PaginatedEvidenceDTO` |
| `GET` | `/api/v1/research-handoffs` | Primary interview validation guides | `dataset_id` | `List[ResearchHandoffDTO]` |
| `POST` | `/api/v1/copilot/query` | Grounded Q&A against current dataset | `CopilotQueryRequestDTO` | `CopilotQueryResponseDTO` |

---

## 14. Frontend Architecture (5 Core Analytical Screens)

```
frontend/src/
├── app/
│   ├── layout.tsx                  # Global Shell (Sidebar, Dataset Switcher, Status Bar)
│   ├── page.tsx                    # Screen 1: Discovery Overview & Metric Tree
│   ├── behavior/page.tsx           # Screen 2: Behavior & Barrier Explorer
│   ├── opportunities/page.tsx      # Screen 3: Opportunity Landscape & Scorer
│   ├── evidence/page.tsx           # Screen 4: Research Evidence Explorer (Faceted)
│   └── research/page.tsx           # Screen 5: Research Priorities & Grounded Copilot
├── components/
│   ├── layout/                     # Sidebar, Navbar, DatasetSelector, JobProgressBar
│   ├── overview/                   # MetricTreeViewer, KPICardGrid, LimitationAlert
│   ├── behavior/                   # IntentDonutChart, JourneyFunnel, BarrierMatrix
│   ├── opportunities/              # OpportunityTable, ScoreBreakdownModal, TraceabilityDrawer
│   ├── evidence/                   # FacetFilterBar, EvidenceCard, SourceBadge
│   └── research/                   # HandoffCard, DisconfirmingProbeList, CopilotChatBox
└── lib/
    ├── api.ts                      # Typed Axios / Fetch Client
    └── constants.ts                # Metric weights, journey stages, categories
```

---

## 15. Deployment Architecture

```mermaid
graph LR
    subgraph VercelEdge["Vercel (Frontend Edge Hosting)"]
        NextJS["Next.js 14 Production App<br/>(Static Generation + Client Hydration)"]
    end

    subgraph RailwayCloud["Railway (Backend & Database Hosting)"]
        FastAPIContainer["FastAPI Docker Container<br/>(Uvicorn Web Server)"]
        PostgresDB[("Managed PostgreSQL Database")]
        FastAPIContainer <--> PostgresDB
    end

    subgraph GeminiAPI["Google AI"]
        GeminiService["Google Gemini 1.5/2.0 API"]
    end

    NextJS <-->|HTTPS / REST API| FastAPIContainer
    FastAPIContainer <-->|Server-Side API Key| GeminiService
```

---

## 16. Security & Environment Variables

### Security Protocol
- **Zero Client-Side API Keys:** `GEMINI_API_KEY` and `DATABASE_URL` reside strictly in server-side environment variables on Railway.
- **CORS Whitelisting:** FastAPI accepts requests only from the production Vercel domain and local `localhost:3000`.
- **Payload & CSV Sanitization:** Input CSVs undergo MIME, size ($\le 10\text{MB}$), and CSV formula injection escaping (`=`, `+`, `-`, `@`).

### Environment Configuration Schema
```env
# Backend (.env on Railway)
ENVIRONMENT=production
PORT=8000
DATABASE_URL=postgresql+asyncpg://postgres:password@host:5432/myntrapulse
GEMINI_API_KEY=AIzaSy...
GEMINI_MODEL=gemini-1.5-flash
MAX_UPLOAD_SIZE_MB=10
CORS_ORIGINS=https://myntra-pulse.vercel.app,http://localhost:3000

# Frontend (.env.production on Vercel)
NEXT_PUBLIC_API_BASE_URL=https://myntra-pulse-api.up.railway.app
NEXT_PUBLIC_APP_NAME="MYNTRA PULSE"
```

---

## 17. Error Handling & Reliability Architecture

| Failure Mode | System Handling & Recovery Mechanism |
| :--- | :--- |
| **LLM Rate Limits (HTTP 429)** | Exponential backoff with jitter (2s, 4s, 8s retries). If exhausted, dataset status updates to `FAILED` with retry button in UI. |
| **Malformed LLM JSON Output** | Multi-tier parser: 1. Native `json.loads` $\to$ 2. Regex bracket parser $\to$ 3. Repair parser (`dirtyjson`) $\to$ 4. Safe retry. |
| **Server Crash during Processing** | On server startup, any job stuck in `PROCESSING` for $>15$ mins is automatically reset to `FAILED` with actionable log message. |
| **Malformed / Corrupt CSV Upload** | Fast-fail rejection at API boundary (`422 Unprocessable Entity`) with specific column error message. |
| **Missing URL / Date in Evidence** | Resilient parser flags missing date as `null` and assigns fallback platform tag without crashing. |
| **Copilot Ungrounded Query** | Returns `INSUFFICIENT_EVIDENCE` fallback: *"Dataset of N records lacks evidence on this query. Recommended for user interviews."* |

---

## 18. Scalability Considerations

1. **Relational Indexing:** B-Tree indexes on `dataset_id`, `relevance_label`, `text_hash`, and `theme_id` ensure sub-50ms query times for datasets up to 50,000 records.
2. **Batched Token Optimization:** AI extractions are chunked into 25-record batches, maximizing context efficiency while staying within provider rate limits.
3. **Client-Side Data Caching:** TanStack Query caches REST responses on the client, eliminating duplicate backend database roundtrips.

---

## 19. Architectural Decisions & Trade-Offs

| Decision | Chosen Approach | Alternative Considered | Rationale & Trade-Off |
| :--- | :--- | :--- | :--- |
| **Architecture Style** | Monolithic FastAPI + PostgreSQL | Microservices + Celery Worker | Monolith eliminates deployment complexity, broker synchronization failures, and network latency for project scope. |
| **Retrieval Strategy** | Exact Relational Theme Mapping | Vector DB / Semantic RAG | Relational mapping provides 100% deterministic traceability back to exact source URLs without embedding hallucination. |
| **AI Provider** | Single Primary Provider (Gemini Flash) | Multi-Provider Gateway | Gemini 1.5/2.0 Flash provides state-of-the-art structured JSON reliability, large context windows, and low latency without multi-provider routing overhead. |
| **Scoring Engine** | Pure Python Deterministic Scorer | LLM Scoring Prompt | LLMs hallucinate numbers; Python calculation guarantees 100% auditable, reproducible mathematical rankings. |

---

## 20. Explicitly Rejected Technologies & Why

| Rejected Technology | Reason for Rejection |
| :--- | :--- |
| ❌ **Pinecone / Weaviate / ChromaDB** | Unnecessary vector database overhead. Relational foreign-key mapping between themes, extractions, and raw evidence provides 100% reproducible evidence traceability. |
| ❌ **Celery + Redis Message Broker** | Adds multiple infrastructure failure points on Railway. FastAPI's native background tasks with PostgreSQL state tracking are lightweight and completely self-contained. |
| ❌ **LangChain / LlamaIndex Heavy Frameworks** | Heavy abstractions add debugging friction and breaking dependency changes. Direct Google Gemini SDK with Pydantic JSON schemas is robust, lean, and transparent. |
| ❌ **Kubernetes / Microservices** | Extreme operational complexity. Single containerized FastAPI service on Railway easily handles the required throughput. |
| ❌ **MCP Servers / Google Docs / Gmail Plugins** | External plugin complexity irrelevant to core product discovery engine requirements. |
