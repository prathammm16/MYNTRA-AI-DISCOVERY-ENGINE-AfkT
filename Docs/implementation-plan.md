# MYNTRA PULSE: AI-Powered Wishlist Discovery Engine
## Revised Product Management Implementation Plan & Engineering Roadmap

---

## 1. Implementation Plan Audit & Critical Review

### 1.1 What We Are Keeping (Core Value & Robust Capabilities)
- **Full-Stack Production System:** Next.js 14 frontend + FastAPI (Python 3.11) backend + PostgreSQL on Railway/Vercel.
- **Empirical Grounding:** Real public fashion shopping discussions (Play Store, App Store, Reddit) with strict evidence immutability and zero fabricated metrics.
- **Rich Behavioral Extraction:** Moving beyond sentiment to extract user context, wishlist intent, desired outcomes, barriers, root causes, uncertainties, workarounds, and journey stages.
- **Evidence Traceability Chain:** Full navigation from $\text{Opportunity} \to \text{Theme} \to \text{Behavior} \to \text{Evidence Excerpt} \to \text{Source URL}$.
- **Deterministic Opportunity Prioritization:** Backend mathematical scoring separated from arbitrary LLM guessing.
- **Grounded Discovery Copilot:** Conversational research assistant strictly bounded by ingested evidence with citation enforcement.
- **Primary Research Handoff:** Structured bridge to the next project phase (5–6 real user interviews with disconfirming questions).

### 1.2 What We Are Removing or Simplifying (Over-Engineering Audit)
| Component in Previous Plan | Audit Verdict | Revision / Lean Alternative |
| :--- | :---: | :--- |
| **Vector DB / Pinecone / pgvector** | ❌ **Removed** | Unnecessary complexity for datasets of 500–2,000 records. Standard PostgreSQL relational indexing and exact relational mapping between themes and evidence provide 100% deterministic traceability without embedding drift. |
| **17-Stage Micro-Pipeline** | ⚠️ **Simplified** | Consolidated into a streamlined **5-Stage Pipeline** (Ingest $\to$ Extract $\to$ Cluster $\to$ Score $\to$ Handoff). Reduces latency, token cost, and intermediate failure points. |
| **Multiple Multi-Provider LLM Switching** | ⚠️ **Simplified** | Standardized on **Google Gemini (gemini-1.5-flash / gemini-2.0-flash)** with structured Pydantic JSON schemas. Environment-configurable without complex runtime router overhead. |
| **Heavy Celery / Redis Broker Infrastructure** | ❌ **Removed** | Replaced with FastAPI's native `BackgroundTasks` / async queue with database state tracking (`PENDING` $\to$ `PROCESSING` $\to$ `COMPLETED` / `FAILED`). Zero external worker dependencies needed. |
| **Excessive Frontend Screen Fragmentation (6+ screens)** | ⚠️ **Streamlined** | Consolidated into **5 high-impact, analytical screens** prioritizing product thinking depth over UI shallowness. |

### 1.3 What Was Missing & Is Now Added
1. **Explicit Metric Decomposition Layer:** Direct mathematical and behavioral decomposition of the primary metric (**30-Day Wishlist-to-Purchase Conversion**) into Product Outcomes, User Behaviors, and Friction Points before opportunity ranking.
2. **Epistemological Separation of Finding vs. Inference vs. Hypothesis:** Explicit UI badges and data schemas separating *Empirical Observations* (raw quotes), *AI Inferences* (extracted patterns), *PM Hypotheses* (assumptions), *Opportunity Areas*, and *Validated Findings*.
3. **Data-Derived vs. PM-Assessed Scoring Separation:** Opportunity scoring explicitly splits objective data metrics (Evidence Strength, Frequency, Metric Proximity) from PM hypothesis inputs (User Impact severity, Feasibility).
4. **Primary Research Handoff with Disconfirming Probes:** Direct interview guide generation with questions designed to *disprove* hypotheses during 5–6 user interviews.

### 1.4 Biggest Technical Risks & Mitigation
1. **LLM Rate Limits during Batch Parsing:** Mitigated via small batched prompts ($\le 25$ items per batch) with exponential backoff and persistent progress checkpoints in PostgreSQL.
2. **Evaluator Distrust of AI Outputs:** Mitigated by displaying raw source URLs, exact quote excerpts, and a clickable *"Why this score?"* mathematical modal on every opportunity card.
3. **Sparse Public Data on Specific Niches:** Mitigated by explicit `INSUFFICIENT_EVIDENCE` fallback states in both the Copilot and Analytics views.

---

## 2. Revised Lean Implementation Architecture

```mermaid
graph TD
    subgraph Frontend["Frontend: Next.js 14 (App Router) on Vercel"]
        UI1[1. Discovery Overview & Metric Tree]
        UI2[2. Behavior & Barrier Explorer]
        UI3[3. Opportunity Landscape & Scorer]
        UI4[4. Evidence Explorer & Filter]
        UI5[5. Research Priorities & Copilot]
    end

    subgraph Backend["Backend: FastAPI (Python 3.11) on Railway"]
        Router[REST API Layer /api/v1]
        
        subgraph Pipeline["5-Stage Discovery Engine"]
            S1[Stage 1: Ingest & Clean Normalization + SHA-256 Dedup]
            S2[Stage 2: Relevance & Multi-Field Behavioral Extractor]
            S3[Stage 3: Semantic Themer & Evidence Linker]
            S4[Stage 4: Metric Mapper & Deterministic Scorer]
            S5[Stage 5: Research Handoff & Grounded Copilot Agent]
        end
    end

    subgraph Database["Database: PostgreSQL on Railway"]
        DB[(Datasets, Evidence, Extractions, Themes, Opportunities, Scores)]
    end

    subgraph AI["AI Layer"]
        LLM[Google Gemini 1.5/2.0 Flash with Pydantic JSON Mode]
    end

    Frontend <-->|HTTPS / JSON REST| Router
    Router --> Pipeline
    Pipeline <--> DB
    S2 <--> LLM
    S3 <--> LLM
    S5 <--> LLM
```

---

## 3. Metric Decomposition Layer

To establish rigorous **Data & Metrics Orientation**, the engine explicitly maps how observed user behaviors connect to the core business metric:

$$\text{Primary Metric: 30-Day Wishlist-to-Purchase Conversion Rate} = \frac{\text{Users purchasing } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users adding } \ge 1 \text{ item to wishlist}}$$

### 3.1 Metric Tree Decomposition
```mermaid
graph TD
    M0["Primary Metric: 30-Day Wishlist-to-Purchase Conversion"]
    
    M0 --> O1["Product Outcome 1: Wishlist Revisit Rate<br/>(% users returning to saved items within 14 days)"]
    M0 --> O2["Product Outcome 2: Shortlist Evaluation Efficiency<br/>(Time & sessions spent evaluating saved items)"]
    M0 --> O3["Product Outcome 3: Decision Confidence Progression<br/>(% wishlisted items moved to cart vs abandoned)"]
    
    O1 --> B1["User Behavior: Revisit & Re-evaluation<br/>Trigger: Price drop, restock, or occasion proximity"]
    O2 --> B2["User Behavior: Cross-Product Comparison<br/>Actions: Comparing 3-5 saved items on size, fabric, rating"]
    O3 --> B3["User Behavior: Uncertainty Resolution<br/>Actions: Checking customer photos, sizing charts, returns"]
    
    B1 --> F1["Friction: Revisit Friction & Out-of-Stock Delays"]
    B2 --> F2["Friction: Sizing Ambiguity & Comparison Overload"]
    B3 --> F3["Friction: Trust Deficit & External Workaround Dropout"]
```

### 3.2 Metric Proximity Classification Rules
Every discovered opportunity is categorized by its proximity to this metric tree:
- **DIRECT (Score: 90–100):** Directly removes friction during the post-wishlist decision moment (e.g., resolving size/fit doubt on a shortlisted dress).
- **STRONG INDIRECT (Score: 75–89):** Enhances shortlist comparison or re-engagement triggers (e.g., cross-brand specification comparisons).
- **MODERATE INDIRECT (Score: 50–74):** General product discovery or pre-save evaluation hesitations.
- **WEAK / UNKNOWN (Score: 10–49):** Peripheral or platform-wide logistics complaints without wishlist decision relevance.

---

## 4. Rich Behavioral Discovery Model

For every relevant public conversation, the engine extracts structured analytical dimensions without forcing data when signals are absent:

```
Structured Behavioral Schema per Record:
├── A. User Context
│   ├── User Archetype (e.g., Occasion-driven, Bargain-watcher, High-uncertainty shopper)
│   └── Category Context (e.g., Ethnic Wear, Western Formal, Footwear)
├── B. Wishlist Intent Classification
│   ├── ACTIVE_PURCHASE_INTENT      (Immediate intent waiting for trigger/confirmation)
│   ├── SHORTLISTING_COMPARISON     (Evaluating 2-5 shortlisted options)
│   ├── BOOKMARKING_INSPIRATION     (Saving aesthetic ideas with indefinite purchase timeline)
│   └── UNKNOWN_OR_UNCLEAR          (Insufficient context)
├── C. Desired User Outcome         (What was the shopper trying to achieve?)
├── D. Primary Barrier Discovered    (What prevented or delayed purchase?)
├── E. Root Cause                   (Why does this barrier exist in the user's mind?)
├── F. Remaining Uncertainty        (Unanswered questions: e.g., 'Will this shrink after wash?')
├── G. External Workarounds         (Actions taken outside Myntra: YouTube hauls, Reddit sizing threads)
├── H. Journey Stage Location       (Where in the 11-stage journey did the drop-off occur?)
└── I. Extraction Confidence & Limitations
```

---

## 5. Transparent Opportunity Scoring Methodology

The scoring engine completely separates **Data-Derived Measures** (objective counts and rules) from **PM Hypothesis Assessments** (explicitly marked assumptions).

$$\text{Final Opportunity Score} = \underbrace{(0.25 \times \text{ES}) + (0.25 \times \text{MP}) + (0.20 \times \text{FR})}_{\text{Data-Derived Components (70%)}} + \underbrace{(0.15 \times \text{UI}) + (0.15 \times \text{FE})}_{\text{PM Hypothesis Components (30%)}}$$

```mermaid
graph LR
    subgraph DataDerived["Data-Derived Metrics (70% Weight)"]
        ES["Evidence Strength (25%)<br/>Volume + Source Diversity"]
        MP["Metric Proximity (25%)<br/>Direct vs Indirect Rule Mapping"]
        FR["Frequency (20%)<br/>% of Relevant Dataset Evidence"]
    end
    
    subgraph PMAssessment["PM Assessment & Hypotheses (30% Weight)"]
        UI["User Impact Severity (15%)<br/>Blocker (95) vs High (80) vs Mod (60)"]
        FE["Product Feasibility (15%)<br/>Product Addressability Index"]
    end

    DataDerived --> Score["Transparent Opportunity Score (0-100)"]
    PMAssessment --> Score
```

### 5.1 Component Definitions & Safeguards
1. **Evidence Strength ($\text{ES}$, 25%):** Calculated from volume and source diversity. Capped at $65$ if only one source exists; requires $\ge 3$ distinct sources (e.g. Play Store + Reddit + App Store) for $100$.
2. **Metric Proximity ($\text{MP}$, 25%):** Deterministic rule based on the Metric Decomposition Layer (`DIRECT` = 95, `STRONG_INDIRECT` = 80, `MODERATE` = 60, `WEAK` = 30).
3. **Frequency ($\text{FR}$, 20%):** $\min(100.0, \frac{\text{Theme Evidence Count}}{\text{Total Relevant Evidence}} \times 100 \times 2.5)$.
4. **User Impact Severity ($\text{UI}$, 15%):** Graded by severity of behavioral drop-off: `BLOCKER` (95), `HIGH` (80), `MODERATE` (60), `LOW` (35).
5. **Product Feasibility ($\text{FE}$, 15%):** Assessed product addressability (Discovery/UX solutions = 85–95; Heavy supply-chain logistics = 40–60).

---

## 6. Revised Phase-Wise Implementation Plan

```mermaid
gantt
    title Revised Lean Implementation Roadmap
    dateFormat  YYYY-MM-DD
    section Core Engineering
    Phase 1: Foundation & Data Modeling         :p1, 2026-08-21, 2d
    Phase 2: Ingestion & Behavioral Extractor   :p2, after p1, 2d
    Phase 3: Theming, Metric Tree & Scorer      :p3, after p2, 2d
    Phase 4: Research Handoff & Grounded Copilot:p4, after p3, 2d
    Phase 5: Frontend Development (5 Screens)   :p5, after p2, 5d
    section Quality & Release
    Phase 6: End-to-End Audit & Verification    :p6, after p4, 2d
    Phase 7: Public Deployment on Vercel/Railway:p7, after p6, 1d
```

### Phase 1: Foundation, Evidence Schema & Data Modeling
- **Goal:** Set up full-stack repository, async PostgreSQL database, and seed curated public dataset.
- **Tasks:**
  1. Initialize monorepo directory layout (`frontend/`, `backend/`, `data/`, `Docs/`).
  2. Setup FastAPI backend with async SQLAlchemy 2.0, Alembic, and Pydantic Settings.
  3. Create relational database schema: `datasets`, `raw_evidence`, `processed_evidence`, `behavior_extractions`, `themes`, `opportunities`, `opportunity_scores`.
  4. Assemble `data/preloaded_dataset.csv` with authentic public records from Play Store, App Store, and Reddit (`r/IndianFashionAddicts`, `r/TwoXIndia`) with exact URLs and dates.
- **Deliverable / Verification Gate:** Database migrations execute cleanly; preloaded dataset parses with 100% column and URL validity.
- **Failure Conditions:** Database connection errors or missing source URLs in seed data.

---

### Phase 2: Ingestion, Cleaning & Multi-Field Behavioral Extractor
- **Goal:** Build resilient CSV ingestion, SHA-256 deduplication, and structured AI behavioral extraction.
- **Tasks:**
  1. Implement `IngestionService` supporting Mode A (preloaded) and Mode B (user CSV upload) with MIME, encoding, and schema validation.
  2. Build `CleanerService` with text normalization and SHA-256 deduplication.
  3. Implement `ai/gemini_service.py` leveraging Gemini 1.5/2.0 Flash with strict Pydantic JSON schemas.
  4. Implement `ExtractionService` extracting User Context, Wishlist Intent, Barriers, Uncertainties, Workarounds, and Journey Stages.
- **Deliverable / Verification Gate:** Ingestion pipeline processes 500+ records asynchronously; behavioral dimensions are populated in PostgreSQL with confidence scores.
- **Failure Conditions:** LLM hallucinating fake fields or failing JSON schema validation.

---

### Phase 3: Semantic Theming, Metric Tree Mapping & Deterministic Scoring
- **Goal:** Group extracted behaviors into Discovery Themes, map them to the Metric Tree, and compute deterministic opportunity scores.
- **Tasks:**
  1. Implement `ClusteringService` to cluster recurring barriers into named Discovery Themes and populate `theme_evidence_map`.
  2. Implement `OpportunityService` synthesizing themes into Opportunity Areas ($\text{Observed Behaviour} \to \text{Barrier} \to \text{Unmet Need} \to \text{Opportunity} \to \text{Metric Link}$).
  3. Implement `ScoringService` executing the deterministic Python scoring algorithm with breakdown explanations.
  4. Expose core analytical REST endpoints: `/api/v1/insights/overview`, `/api/v1/insights/intent`, `/api/v1/opportunities`, `/api/v1/evidence`.
- **Deliverable / Verification Gate:** Deterministic scorer ranks opportunities with full component breakdown; score recalculates instantaneously when evidence weights change.
- **Failure Conditions:** Hardcoded scores or scores generated directly by LLM.

---

### Phase 4: Primary Research Handoff & Grounded Discovery Copilot
- **Goal:** Build the PM research handoff module and the evidence-grounded Copilot RAG service.
- **Tasks:**
  1. Implement `ResearchHandoffService` generating interview guides for top opportunities:
     - Target Behavioral Segment
     - What Public Evidence Proves vs. Critical Unknowns
     - Behavioral Hypotheses to Validate
     - Suggested Interview Questions & **Disconfirming Probes**
  2. Implement `CopilotService` providing conversational research Q&A strictly grounded in the database with citation linking (`evidence_id`, `source_url`) and `"Insufficient evidence"` fallback.
- **Deliverable / Verification Gate:** Copilot answers test research queries with exact citations and refuses to fabricate private internal conversion rates.
- **Failure Conditions:** Copilot answering out-of-dataset questions without citation or refusing to admit data gaps.

---

### Phase 5: High-Impact Frontend Development (5 Streamlined Screens)
- **Goal:** Build a sleek, responsive Next.js 14 web application delivering maximum analytical depth across 5 core views.
- **Tasks:**
  1. **Layout & Global Shell:** Sidebar navigation, active dataset switcher, real-time job status banner, dark/light theme.
  2. **Screen 1 — Discovery Overview & Metric Tree (`/`):** Primary metric display, visual metric tree decomposition, dataset statistics, and top behavioral insights.
  3. **Screen 2 — Behavior & Barrier Explorer (`/behavior`):** Visual distribution of Wishlist Intent, 11-stage Journey Funnel, Barrier Severity Matrix, and External Workarounds.
  4. **Screen 3 — Opportunity Landscape & Scorer (`/opportunities`):** Ranked matrix, sortable columns, score breakdown pills, and Opportunity Detail Drawer with full evidence chain.
  5. **Screen 4 — Research Evidence Explorer (`/evidence`):** Faceted search (by Source, Theme, Barrier, Journey Stage, Confidence) with expandable transcript cards and verified source links.
  6. **Screen 5 — Research Priorities & Copilot (`/research`):** Primary research handoff cards (interview questions + disconfirming probes) + embedded Grounded Discovery Copilot.
- **Deliverable / Verification Gate:** All 5 screens render dynamically from backend REST APIs with responsive layouts and zero console errors.
- **Failure Conditions:** Mock or static data displayed instead of active backend API responses.

---

### Phase 6: End-to-End Testing, Audit & Evaluator Journey Simulation
- **Goal:** Run complete test suite and simulate the full Evaluator Journey.
- **Tasks:**
  1. Execute unit and integration tests (`pytest` for backend, `jest`/`react-testing-library` for frontend).
  2. Perform full 12-step Evaluator Journey walkthrough.
  3. Run Edge-Case Audit against [Docs/edge-case.md](file:///d:/PM%20Fellowship%20(Projects)/1_Grad_Project/MYNTRA%20AI%20DISCOVERY%20ENGINE/Docs/edge-case.md).
  4. Verify data integrity: Zero fabricated metrics, zero hallucinated quotes, explicit DEMO/REAL labels.
- **Deliverable / Verification Gate:** 100% test pass rate and clean execution of all 12 evaluator steps.
- **Failure Conditions:** Any unhandled exceptions or broken source hyperlinks.

---

### Phase 7: Production Deployment & Public Release
- **Goal:** Deploy containerized FastAPI backend to Railway and Next.js frontend to Vercel.
- **Tasks:**
  1. Containerize backend via `Dockerfile` and deploy to Railway with managed PostgreSQL.
  2. Run database migrations (`alembic upgrade head`) and seed preloaded public dataset.
  3. Deploy frontend to Vercel with `NEXT_PUBLIC_API_BASE_URL` linked to Railway.
  4. Execute public smoke test and document live URLs in README.
- **Deliverable / Verification Gate:** Publicly accessible web application operational with active database and AI analysis.
- **Failure Conditions:** CORS errors, SSL failures, or exposed API keys on client.

---

## 7. Data Collection Strategy

| Source Tier | Public Source Platform | Target Forums / Endpoints | Extraction Focus |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Core)** | **Google Play Store & Apple App Store** | Myntra App Reviews (1–4 Star reviews focusing on shopping, saving, sizing) | Post-wishlist friction, sizing uncertainty, return workarounds, price tracking behavior. |
| **Tier 1 (Core)** | **Reddit Discussions** | `r/IndianFashionAddicts`, `r/TwoXIndia`, `r/IndianSkincareAddicts`, `r/india` | Honest peer shopping advice, why users save vs buy, external research hauls, sizing comparisons. |
| **Tier 2 (High Value)**| **Public Fashion Forums & Q&As** | Consumer complaint boards, YouTube fashion review comments | Workarounds (ordering multiple sizes), fabric quality doubts vs photos. |

### Data Integrity Safeguards
- **Real vs. Demo Labeling:** The UI prominently displays a badge: `REAL PUBLIC DATASET (N records)` or `DEMO / SYNTHETIC DATASET (N records)`.
- **Source Verification:** Every evidence record contains a verified external URL, publication date, and author/platform identifier.

---

## 8. Primary Research Handoff Specification (5–6 User Interviews)

The Discovery Engine serves as the upstream intelligence engine that prepares the PM for primary user interviews.

```
Structured Research Handoff Output per Top Opportunity:
├── 1. Problem Space Title & Opportunity Rank
├── 2. Target Behavioral Segment (e.g., Occasion-driven shoppers with high shortlist count)
├── 3. What Public Evidence Proves (Known facts supported by N quotes across M sources)
├── 4. Critical Unknowns (What cannot be determined from public text alone)
├── 5. Behavioral Hypotheses to Validate
├── 6. Suggested Primary Interview Questions (Open-ended exploratory probes)
├── 7. Disconfirming Probes (Questions designed to test if the problem is NOT critical)
└── 8. Evidence of Falsification (What user answer would prove this hypothesis wrong?)
```

---

## 9. Evaluator Journey (12-Step Verification)

An evaluator assessing Myntra Pulse can execute the following seamless 12-step journey:

```mermaid
flowchart TD
    E1["1. Open Live Web App"] --> E2["2. Review Metric Tree & Business Objective"]
    E2 --> E3["3. Inspect Preloaded Dataset & Sources"]
    E3 --> E4["4. Run or View AI Analysis Progress"]
    E4 --> E5["5. Explore Wishlist Intent & Journey Funnel"]
    E5 --> E6["6. Inspect Discovered Barriers & Workarounds"]
    E6 --> E7["7. Navigate Opportunity Landscape & Scoring Breakdown"]
    E7 --> E8["8. Click Opportunity to Open Full Traceability Drawer"]
    E8 --> E9["9. Trace Opportunity -> Theme -> Raw Evidence -> Source URL"]
    E9 --> E10["10. Review Research Priorities & Interview Handoff"]
    E10 --> E11["11. Ask Grounded Question to Discovery Copilot"]
    E11 --> E12["12. Verify Grounded Citations & Stated Limitations"]
```

---

## 10. 80%+ Evaluation Readiness Checklist

### Clarity & Depth of Thought
- [ ] **Metric Decomposition:** Primary metric (30-day conversion) is explicitly broken down into Product Outcomes, User Behaviors, and Friction Points.
- [ ] **Epistemological Integrity:** Clear visual and structural distinction between *Observations*, *Inferences*, *Hypotheses*, *Opportunities*, and *Validated Findings*.
- [ ] **No Premature Solutions:** The system focuses strictly on discovering and prioritizing problem spaces, **not** prescribing final features.
- [ ] **Research Bridge:** Clear handoff to 5–6 user interviews with explicit disconfirming questions.
- [ ] **Honest Limitations:** Transparent display of data boundaries, sample sizes, and unknown variables.

### Data & Metrics Orientation
- [ ] **Zero Fabricated Metrics:** No fake conversion rates, revenue uplift, or synthetic user numbers.
- [ ] **Reproducible Evidence Counts:** Every percentage and chart is backed by real underlying database records with clear denominators ($N / \text{Total}$).
- [ ] **Deterministic Scoring:** Mathematical formulas compute scores in Python backend with visible component breakdown.
- [ ] **Data vs. Assumption Separation:** Scoring clearly separates data-derived signals (70%) from PM hypothesis assumptions (30%).
- [ ] **Authentic Source Links:** Direct hyperlinks to real Play Store and Reddit discussion threads.

### Creativity of Approach
- [ ] **Rich Behavioral Discovery:** Discovers non-obvious behavioral patterns (workarounds, external research dropouts, multi-size ordering) rather than basic sentiment.
- [ ] **Root Cause Extraction:** Uncovers *why* barriers exist (e.g. cross-brand sizing inconsistency vs size chart inaccuracy).
- [ ] **Strategic Prioritization:** Enables multi-opportunity trade-off comparison rather than jumping to the first idea.

### Technical & Functional Execution
- [ ] **Functional Full-Stack App:** Real Next.js frontend communicating with a real FastAPI backend and PostgreSQL database.
- [ ] **Real AI Processing:** Structured JSON extraction powered by Google Gemini with strict schema validation.
- [ ] **Public Deployment:** Fully deployed and operational on Vercel (Frontend) and Railway (Backend).
- [ ] **Secure API Keys:** LLM keys and credentials stored strictly in backend environment variables.
- [ ] **Grounded Copilot:** Conversational agent provides verified citations and refuses speculative questions.
