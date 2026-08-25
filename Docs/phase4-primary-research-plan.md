# Phase 4: Primary Research Preparation & User Interview Plan

**Project:** Myntra Pulse — AI-Powered Wishlist Discovery Engine  
**Purpose:** Transform empirical Phase 3 discovery findings into a structured primary research protocol to validate, refine, or contradict opportunity areas through 5–6 real user interviews.  
**Discovery Corpus Analyzed:** 1,123 raw records $\to$ 945 unique records $\to$ 386 relevant behavioural items across Google Play Store, Apple App Store, and Reddit.  
**Primary Business Metric:** 30-Day Wishlist-to-Purchase Conversion Rate ($\frac{\text{Users purchasing } \ge 1 \text{ wishlisted item within 30 days}}{\text{Users adding } \ge 1 \text{ item to wishlist}}$)  
**Status:** **RESEARCH CANDIDATES PREPARED — ZERO FAKE / SYNTHETIC INTERVIEWS CREATED**

---

## 1. Research Objective & Context

The AI Discovery Engine has surfaced 5 distinct behavioral themes and ranked opportunity areas from public feedback. However, **public data captures only self-reported friction and symptoms**, not verified root causes or causal willingness-to-pay triggers.

### Core Research Objective:
> *Conduct 5–6 semi-structured behavioural interviews with active Myntra shoppers to test whether the top 3 opportunity areas represent genuine decision bottlenecks, uncover emotional/contextual nuances, and identify disconfirming evidence before selecting a final problem.*

---

## 2. Top 3 Research Candidates (`RESEARCH CANDIDATE — NOT VALIDATED`)

```mermaid
graph TD
    A[Phase 3 Scaled Discovery Findings] --> B[Candidate 1: Dynamic Price & Promotional Timing Transparency<br>Score: 87.8/100 | 193 Records]
    A --> C[Candidate 2: Zero-Risk Try-and-Decide Decision Safety Net<br>Score: 79.2/100 | 89 Records]
    A --> D[Candidate 3: Cross-Brand Size & Measurement Standardization Engine<br>Score: 78.0/100 | 56 Records]
```

### Candidate 1: Dynamic Price & Promotional Timing Transparency
- **Status:** `RESEARCH CANDIDATE — NOT VALIDATED`
- **Linked Phase 3 Theme:** `THEME_GENERAL_CONSIDERATION_DROP` (Price Timing & Stockout Friction)
- **Observed Behaviour:** Shoppers accumulate 10+ saved items with intent to purchase during sales, but postpone checkout waiting for price drops or salary credit, leading to sudden out-of-stock events in popular sizes.
- **Identified Barrier:** Unpredictability in discount timing and absence of size-level scarcity visibility.
- **Why It Affects Wishlist Conversion:** Postponing purchase past the 7–14 day mark significantly increases the probability of stock depletion, converting active purchase shortlists into dead bookmarks.
- **Evidence Count:** **193 records** (App Store: 106, Play Store: 82, Reddit: 5)
- **Contradictory Evidence:** Highly deal-driven shoppers actively monitor external coupon channels (Telegram, Reddit) and complete purchase immediately when deep discounts trigger.
- **Key Limitations:** Public reviews rarely state the exact discount threshold needed to trigger immediate conversion.
- **Unanswered Research Questions:**
  1. *What discount depth or coupon trigger is required to compress the decision window from 20 days to <48 hours?*
  2. *Does inventory countdown urgency encourage immediate checkout or induce panic abandonment?*

---

### Candidate 2: Zero-Risk Try-and-Decide Decision Safety Net
- **Status:** `RESEARCH CANDIDATE — NOT VALIDATED`
- **Linked Phase 3 Theme:** `THEME_RETURN_FEE_EXPERIMENTATION_FRICTION`
- **Observed Behaviour:** Shoppers who previously ordered dual sizes (M & L) to keep the best fit now keep items in their wishlist indefinitely due to return/exchange convenience fees (₹20–₹50).
- **Identified Barrier:** Psychological loss aversion against paying return fees when trying unfamiliar apparel brands or uncertain fits.
- **Why It Affects Wishlist Conversion:** Eliminating the shopper's primary trial-and-error workaround halts experimentation, directly increasing 30-day wishlist stagnation.
- **Evidence Count:** **89 records** (Play Store: 42, App Store: 38, Reddit: 9)
- **Contradictory Evidence:** Some shoppers absorb the return fee as a minor convenience cost or visit physical malls to try clothes offline.
- **Key Limitations:** Public data does not reveal whether return fee friction affects all apparel categories equally (e.g. fast fashion vs premium ethnic wear).
- **Unanswered Research Questions:**
  1. *What is the price elasticity threshold of return convenience fees on cart checkout completion?*
  2. *Would a doorstep size exchange guarantee solve the barrier without increasing overall logistics return volume?*

---

### Candidate 3: Cross-Brand Size & Measurement Standardization Engine
- **Status:** `RESEARCH CANDIDATE — NOT VALIDATED`
- **Linked Phase 3 Theme:** `THEME_SIZE_FIT_CONTRADICTION`
- **Observed Behaviour:** Shoppers shortlist 3–4 ethnic or western garments across different vendor brands (e.g. Libas, Anouk, Sangria) but experience decision paralysis because nominal sizes (Size M) provide contradictory bust/waist dimensions.
- **Identified Barrier:** Non-standard vendor size tables and missing garment-level measurements.
- **Why It Affects Wishlist Conversion:** Size uncertainty occurs at the exact moment of moving an item from wishlist to cart ($\text{MP}=95.0$).
- **Evidence Count:** **56 records** (App Store: 33, Reddit: 12, Play Store: 11)
- **Contradictory Evidence:** Repeat shoppers stick to 1–2 trusted brands where their personal size is proven, bypassing sizing confusion entirely.
- **Key Limitations:** Public feedback highlights extreme fit failures but does not capture silent drop-offs from subtle size chart ambiguity.
- **Unanswered Research Questions:**
  1. *Do shoppers prefer inputting exact body measurements or comparing against an existing garment they already own?*
  2. *What proportion of wishlist drop-off is driven by past return trauma vs current size chart ambiguity?*

---

## 3. Behavioural Target-Segment Hypotheses

> [!IMPORTANT]
> **Segment Rule:** Demographic traits (age, income, city tier) are omitted due to lack of verified public signals. Only observable shopping context and behavioral signals are used.

### Segment Hypothesis 1 (Sale/Price Driven Cohort):
> **SEGMENT HYPOTHESIS:**  
> Users who *accumulate high-volume saved items (10+ items) with intent to buy during sales* may experience *sudden size stockouts and permanent drop-off* when *waiting indefinitely for price reduction triggers or salary credit*.  
> **STATUS:** Hypothesis — requires validation through primary research.

### Segment Hypothesis 2 (Risk-Averse Trial Cohort):
> **SEGMENT HYPOTHESIS:**  
> Users who *are uncertain about new brand sizing or fabric drape* may *postpone wishlist checkout indefinitely or visit physical malls* when *fixed return convenience fees penalize multi-size ordering*.  
> **STATUS:** Hypothesis — requires validation through primary research.

### Segment Hypothesis 3 (Multi-Brand Comparison Cohort):
> **SEGMENT HYPOTHESIS:**  
> Users who *shortlist multiple garments across different vendor brands for a specific occasion* may *experience decision paralysis and wishlist stagnation* when *brand size charts provide contradictory bust/waist measurements for the same nominal size*.  
> **STATUS:** Hypothesis — requires validation through primary research.

---

## 4. Epistemic Traceability Breakdown

| Candidate | Actual Discovery Finding | AI / Analytical Interpretation | Hypothesis to Validate | Critical Unknown |
| :--- | :--- | :--- | :--- | :--- |
| **Candidate 1: Price & Sale Timing** | 193 records describe wishlisting items for price drops that deplete in stock. | Waiting for sales without stock visibility causes high 30-day conversion drop-off. | Providing stock scarcity indicators will accelerate the decision window before sizes deplete. | Does stock countdown create urgency or cause panic drop-off? |
| **Candidate 2: Return Fee Safety Net** | 89 records describe return fees stopping multi-size trial workarounds. | Return fees create psychological loss aversion that freezes wishlists into dormancy. | Offering conditional return waivers or doorstep size exchanges will reactivate stagnant lists. | What is the exact price elasticity threshold of return fees on checkout? |
| **Candidate 3: Size Standardization** | 56 records describe contradictory bust/waist tables across ethnic/western brands. | Non-standard vendor size tables cause decision paralysis at the cart-add step. | Standardizing size tables against a unified reference eliminates comparison paralysis. | Do users prefer personal body measurements or brand-to-brand mapping? |

---

## 5. Participant Recruitment Screener (Target: 5–6 Participants)

### A. Inclusion Criteria:
- Has shopped on Myntra for apparel/fashion at least 2 times in the last 6 months.
- Currently has at least 3 active saved/wishlisted fashion items on Myntra.
- Has evaluated a saved item in the last 30 days and either purchased, postponed, or abandoned it.
- Willing to participate in a 30-minute semi-structured video/audio interview.

### B. Exclusion Criteria:
- Has never used the Myntra wishlist/save feature.
- Employees of Myntra, Flipkart, or direct fashion e-commerce competitors.
- Cannot recall past fashion shopping evaluation journeys.

### C. Screening Questions & Qualifying Matrix:

| Question ID | Screener Question | Qualifying Responses | Candidate Fit Alignment |
| :---: | :--- | :--- | :--- |
| **SQ1** | How often do you browse or shop for clothes on Myntra? | • Multiple times a week<br>• 2–4 times a month | Baseline Activity Filter |
| **SQ2** | Approximately how many items do you currently have in your Wishlist? | • 1–5 items<br>• 6–20 items<br>• 20+ items | Saved Items Engagement |
| **SQ3** | Think about the last item you saved in your wishlist. What happened to it? | • Waited for a sale/price drop<br>• Unsure about size/fit and postponed<br>• Purchased within a few days<br>• Bought elsewhere/offline | Journey Outcome Filter |
| **SQ4** | When shortlisting clothes across multiple brands, what is the biggest reason you hesitate? | • Waiting for discounts / salary credit $\to$<br>• Fear of return fees if it fails $\to$<br>• Unsure which size will fit across brands $\to$<br>• Unsure if real fabric looks like studio photos $\to$ | **Candidate 1**<br>**Candidate 2**<br>**Candidate 3**<br>**Candidate 4** |

---

## 6. Semi-Structured Behavioural Interview Guide

> [!CAUTION]
> **Interviewer Directive:** Avoid leading questions (e.g. *"Would you like a feature that standardizes size charts?"*). Focus 100% on **past actual behaviour, real examples, and emotions experienced**.

### Section A: Recent Wishlist Experience (5 mins)
1. *"Walk me through the last time you added a fashion item to your Myntra wishlist. What was the item, and what sparked your interest?"*
2. *"What was in your mind at the exact moment you tapped the heart/save icon? Were you planning to buy immediately, comparing options, or just bookmarking?"*
3. *"How long has that item been sitting in your wishlist?"*

### Section B: Purchase Journey & Decision Velocity (5 mins)
4. *"After adding it to your wishlist, how many times did you revisit that product page?"*
5. *"Did you end up purchasing it? If yes, what specific event or information triggered the checkout?"*
6. *"If you haven't bought it yet, what has delayed you from completing the purchase?"*

### Section C: Uncertainty & Information Gaps (5 mins)
7. *"When looking at that wishlisted item, what details felt unclear or risky?"*
8. *"What information did you feel you needed to see or verify before spending your money?"*
9. *"How did you attempt to resolve that doubt within the Myntra app?"*

### Section D: Comparison & Shortlisting Dynamics (5 mins)
10. *"Did you have other similar items saved in your wishlist to compare against this one?"*
11. *"How did you compare them (e.g. price, size charts, fabric ratings, brand reputation)?"*
12. *"Did comparing multiple brands make your decision easier or more confusing?"*

### Section E: External Research & Off-Platform Actions (5 mins)
13. *"Did you leave the Myntra app at any point to search for more information about that wishlisted product?"*
14. *"Where did you go (e.g. YouTube try-on hauls, Reddit fashion threads, brand website, Google search)?"*
15. *"Did you check whether another shopping app (like Ajio or Amazon) had the same product?"*

### Section F: Workarounds & Coping Behaviour (5 mins)
16. *"Have you ever ordered two different sizes of the same clothing item with the intention of returning one?"*
17. *"How has the return convenience fee affected your willingness to order uncertain sizes or new brands?"*
18. *"Have you ever visited a physical shopping mall just to try on a brand before buying it online?"*

---

## 7. Candidate-Specific Neutral Follow-Up Probes

### For Candidate 1 (Price & Sale Timing):
- *"Tell me about a time you waited for a sale on a wishlisted item. What happened to the product while you were waiting?"*
- *"How do you decide whether an item is worth buying at current price versus waiting for the next big sale event?"*
- *"Have you ever experienced an item selling out in your size while waiting for a coupon? How did you react?"*

### For Candidate 2 (Return / Decision Safety):
- *"Tell me about the last time you hesitated to buy because you weren't 100% confident the garment would fit."*
- *"How much do return fees or return policies weigh on your decision when trying a brand you have never bought before?"*
- *"If you knew an item had guaranteed free doorstep size exchange, would that change when you click buy?"*

### For Candidate 3 (Size / Fit Standardization):
- *"Have you ever ordered your regular size (e.g. M) from a new brand on Myntra and found it was completely different from what you expected?"*
- *"How do you currently interpret brand size charts when buying ethnic wear vs western wear?"*
- *"When comparing two kurtas or shirts in your wishlist, how do you verify which one has the better fit?"*

---

## 8. Structured Interview Evidence Capture Template

```json
{
  "participant_id": "P1",
  "interview_date": null,
  "consent_status": false,
  "screener_responses": {
    "SQ1_frequency": "Awaiting Real Interview Data",
    "SQ2_wishlist_count": "Awaiting Real Interview Data",
    "SQ3_last_item_outcome": "Awaiting Real Interview Data",
    "SQ4_hesitation_reason": "Awaiting Real Interview Data"
  },
  "selected_candidate_fit": "Awaiting Real Interview Data",
  "shopping_context": "Awaiting Real Interview Data",
  "recent_wishlist_example": "Awaiting Real Interview Data",
  "original_reason_for_saving": "Awaiting Real Interview Data",
  "purchase_outcome": "Awaiting Real Interview Data",
  "barriers_encountered": "Awaiting Real Interview Data",
  "uncertainties": "Awaiting Real Interview Data",
  "comparison_behaviour": "Awaiting Real Interview Data",
  "external_research": "Awaiting Real Interview Data",
  "workarounds": "Awaiting Real Interview Data",
  "behavioural_observations": "Awaiting Real Interview Data",
  "direct_quotes": [],
  "interviewer_notes": "Awaiting Real Interview Data"
}
```

---

## 9. Primary Research Synthesis Framework

| Candidate Identifier | Phase 3 Discovery Signal | Primary Research Hypothesis | Validation Criteria (Supported if $\ge 4/6$ participants report) | Primary Research Status |
| :--- | :--- | :--- | :--- | :---: |
| **Candidate 1: Price & Sale Timing** | 193 records on stock depletion during sale waiting. | Stockout fear while waiting for sales is a primary driver of 30-day conversion loss. | Participants explicitly describe losing saved items to stockouts while waiting for discounts. | `Awaiting Real Interview Data` |
| **Candidate 2: Return Fee Safety Net** | 89 records on return fees killing multi-size trials. | Return convenience fees create loss aversion that freezes wishlists into dormancy. | Participants confirm return fees stopped them from ordering uncertain brand sizes. | `Awaiting Real Interview Data` |
| **Candidate 3: Size Standardization** | 56 records on contradictory cross-brand size tables. | Contradictory size tables cause comparison paralysis at the cart-addition step. | Participants report abandoning or stalling wishlists due to contradictory brand size charts. | `Awaiting Real Interview Data` |

---

## 10. Research Limitations & Ethical Safeguards

1. **Recall Bias:** Participants may not recall exact wishlist dates; interviews will anchor on recent shopping sessions (<30 days).
2. **Social Desirability Bias:** Shoppers may under-report impulsive bookmarking; neutral non-judgmental phrasing will be maintained throughout.
3. **No Solution Pitching:** No prototypes, mockups, or hypothetical features will be presented during interviews to prevent confirmation bias.

---

## 11. Exact Process for Ingesting Real Interview Data After Execution

When the 5–6 real user interviews are conducted:
1. Populate each participant transcript into the structured JSON capture format in `data/interviews/participant_P{1..6}.json`.
2. Post transcripts to `POST /api/v1/research/interviews` to persist them to the database.
3. Execute the synthesis comparator to update the validation status (`Supported`, `Partially Supported`, `Contradicted`, `Insufficient Evidence`).
4. Select the final validated user problem based on the synthesis of public evidence + primary interview validation.
