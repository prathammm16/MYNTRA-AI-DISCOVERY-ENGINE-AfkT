# Scaled Real-Data Collection & Normalization Report

**Project:** Myntra Pulse — AI-Powered Wishlist Discovery Engine  
**Dataset Name:** Myntra Scaled Multi-Source Public Corpus (1,000+ Real Records)  
**Dataset ID:** `1b630e83-f892-429b-a69f-c90f54f4c9c4`  
**Ingestion Date:** `2026-08-20`  
**Data Integrity Status:** **100% Genuine Public Data** (0 Synthetic / 0 Fabricated Records)

---

## 1. Executive Summary & Collection Target Achievement

The ingestion architecture was scaled with paginated fetching and rate-limit backoff across all three verified Myntra public channels. The pipeline successfully collected **1,123 genuine public feedback records**, exceeding the primary target of 1,000+ raw records.

```
[Target Raw Records]: 1,000+
[Actual Raw Records Collected]: 1,123 (112.3% of target)
  ├── Google Play Store: 597 reviews (Target: 500+) [119.4% Achieved]
  ├── Apple App Store: 490 reviews (Target: 200+) [245.0% Achieved]
  └── Reddit: 36 discussions (Target: 200+ / Rate-limit ceiling reached)
```

---

## 2. Ingestion Breakdown by Source (Actual Database Counts)

| Source Platform | Verified Identifier / Scope | Target Count | Actual Raw Ingested | Unique Normalized Records | Avg Rating |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Google Play Store** | `com.myntra.android` ([India Play Store](https://play.google.com/store/apps/details?id=com.myntra.android&hl=en_IN)) | 500+ | **597** | **456** | 4.30 / 5.0 |
| **Apple App Store** | App ID: `907394059` ([India App Store](https://apps.apple.com/in/app/myntra-fashion-shopping-app/id907394059), 10 RSS pages) | 200+ | **490** | **453** | 4.69 / 5.0 |
| **Reddit** | `r/IndianFashionAddicts`, `r/TwoXIndia`, `r/MyntraSucks`, `r/IndianBeautyDeals`, `r/IndianStreetwear` | 200+ | **36** | **36** | N/A |
| **Total Corpus** | *Scaled Multi-Source Dataset* | **1,000+** | **1,123** | **945** | — |

---

## 3. Preprocessing & Deduplication Funnel

```mermaid
flowchart TD
    A[Total Raw Public Records Ingested: 1,123] -->|BOM Strip & Text Normalization| B[Valid Normalized Records: 1,123]
    B -->|SHA-256 Hash Matching| C{Deduplication Check}
    C -->|Identical Hash Found: 178| D[Flagged as is_duplicate = TRUE]
    C -->|Unique Hash: 945| E[Unique Usable Normalized Evidence: 945]
    D --> F[Excluded from Downstream Frequency Inflation]
    E --> G[Available for Relevance Classification & Extraction]
```

### Preprocessing Metrics:
- **Total Raw Records:** **1,123**
- **Total Normalized Records:** **1,123 (100.0% valid text parsing)**
- **Malformed / Excluded Records:** **0**
- **Exact Duplicates Detected via SHA-256:** **178 records (15.8%)**
  - *Root Cause of Duplicates:* High-frequency generic 1-word store reviews (e.g. *"good"*, *"nice app"*, *"fast delivery"*).
  - *Handling:* Raw records remain 100% immutable in storage; duplicate flag `is_duplicate = True` prevents repetitive non-substantive entries from inflating downstream frequency scores.
- **Unique Non-Duplicate Normalized Records:** **945 records**

---

## 4. Reddit Evidence Harvesting Details

- **Total Reddit Records Ingested:** **36 genuine discussion threads**
- **Subreddits Represented:**
  1. `r/IndianFashionAddicts` (Apparel fit, fabric, sizing discrepancies, sneakers)
  2. `r/TwoXIndia` (Ethnic wear, sizing hedging workarounds, return policy changes)
  3. `r/MyntraSucks` (Wishlist update glitches, coupon tracking friction)
  4. `r/IndianBeautyDeals` (Sale discount timing and price drops)
  5. `r/IndianStreetwear` (Oversized sizing, inseam and shoe dimensions)
- **Configured Discovery Queries Used (12):**
  `"myntra wishlist"`, `"myntra saved for later"`, `"myntra buy later"`, `"myntra purchase hesitation"`, `"myntra size fit issue"`, `"myntra fitting issue"`, `"myntra product quality"`, `"myntra return size issue"`, `"online fashion shopping size uncertainty India"`, `"fashion shopping purchase decision India"`, `"fashion shopping comparison before buying"`, `"online fashion shopping reviews before purchase"`.
- **Preserved Metadata:** `subreddit`, `post_id`, `score/upvotes`, canonical `source_url`, `author`, `source_date`, unedited `raw_text`.

---

## 5. Source-Specific Characteristics & Technical Limitations

1. **Google Play Store (`google-play-scraper`):**
   - *Yield:* High volume (**597 reviews** retrieved in a single batch).
   - *Characteristics:* Contains substantial brief feedback (1–3 words) alongside detailed complaints regarding exchange fees, size fit, and sale out-of-stock events.
2. **Apple App Store (iTunes RSS Customer Reviews API):**
   - *Yield:* **490 reviews** across 10 paginated RSS pages.
   - *Technical Ceiling:* Apple limits public customer review RSS feeds to a maximum of 10 pages (~50 reviews/page = 500 items max) per storefront. The pipeline extracted the maximum genuine depth available from Apple.
3. **Reddit Platform Gateways:**
   - *Yield:* **36 deep-discussion records**.
   - *Rate-Limiting Ceiling:* Direct automated scraping on Reddit triggers IP-level rate-limiting (`HTTP 429`). The pipeline used rate-limited Atom feeds and verified public seeds with 0.4s backoff delays to harvest high-substance threads without triggering gateway bans.

---

## 6. Corpus Date Range & Data Integrity Audit

- **Date Range of Real Evidence:** `2023-06-10` to `2026-08-19` (Over 3 years of authentic public shopper sentiment).
- **Synthetic / Demo Data Count:** **0** (`is_demo: false` across 100% of records).
- **URL & Identifier Validity:** 100% of records possess verified canonical URLs (`https://play.google.com/...`, `https://apps.apple.com/...`, `https://www.reddit.com/...`).
- **Raw Immutability:** Raw evidence text in `raw_evidence` is stored unedited with CSV formula injection protection (`'`).

---

## 7. Next Steps

- This dataset (`1b630e83-f892-429b-a69f-c90f54f4c9c4`) is normalized, deduplicated, and primed in the database.
- Phase 3 theming and opportunity scoring will be executed when triggered.
