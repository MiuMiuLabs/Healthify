# Roadmap B: long-term vision

Status: **direction and stage order Approved** (D32 in [`decision-log.md`](decision-log.md)). The capabilities inside each stage are Ideas, not requirements: each needs its own decision and spec before work starts.
Date: 2026-12-30

Roadmap B starts after M8 of [Roadmap A](roadmap-a.md). It adds nothing to the MVP. Stages open when their entry condition is met, not on a date.

## 1. Direction

From a local demo for two people to a nutrition assistant that shows where every number comes from. Published accuracy with its limits is the intended differentiator ([`discovery/research.md`](discovery/research.md) §4.3).

## 2. Stages

| Stage | Capabilities (Idea) | Entry condition |
|---|---|---|
| **B1 Better daily use** (local, 0 EUR) | Barcode logging; usual meals; next-meal suggestion; calorie target adjusted for activity | Roadmap A complete (M8) |
| **B2 Closed beta** | Hosting in the EU; API key instead of the founders' sign-in; accounts for outside users; consent, data export and deletion | New decisions on budget and production (D11, D21); consent flow and DPIA (D25); legal review |
| **B3 Expansion** | Wearables beyond the phone's step data; community (shared recipes); markets beyond Greece (D9) | The beta shows that people keep using the product; the measure and threshold are set before the beta starts |

B1 comes first because it needs no hosting, no outside users and no paid services. B2 carries most of the cost and legal work, so it opens only by an explicit decision.

### Dependencies

- Barcode logging needs a packaged-food source and a check of its licence duties. Open Food Facts is the candidate (ODbL, share-alike).
- Usual meals and next-meal suggestions need the log from M3 and M5.
- An activity-adjusted target needs the step data from M4.
- Community needs accounts, moderation and the consent work of B2.
- Each new market needs its own food composition and venue sources.

### Optional

- **Photo and voice logging:** only if it passes the same kind of evaluation as chat logging (D29). Peer-reviewed tests put energy estimates from photos at about 36% error ([`discovery/research.md`](discovery/research.md), source 45).
- **Tools for dietitians:** only if there is demonstrated demand.

### Out of scope

- Advice for diagnosed conditions: it could move the product towards medical device rules ([`discovery/research.md`](discovery/research.md) §5.2).
- Scraping delivery platforms: rejected in [`discovery/round2-discussion-mobile-ai.md`](discovery/round2-discussion-mobile-ai.md) §4.

## 3. Architecture evolution

| When | What |
|---|---|
| Kept in mind during Roadmap A (Recommendation) | A user id on every user-owned record; the AI provider only behind ai-brain; the source stored with every food; no single-country assumption in the data (D9) |
| Only in B2 | Backups with a tested restore; monitoring and alerts; AI cost limits per user; a public entry point to replace the WireGuard-only access; review of whether one PostgreSQL per service (D17) still pays off when hosted |
| Only if measurements call for it | Kubernetes; a dedicated vector database (D17) |

## 4. Risks

| Risk | Stage | Response |
|---|---|---|
| AI cost per user | B2 | Measure cost per logged meal before opening the beta; limits per user |
| GDPR duties for health and location data | B2 | DPIA, explicit consent and professional legal review before the first outside user |
| Food database licences | B1, B2 | Check licence and share-alike duties per source before use |
| Two founders operating nine services | B2 | Reduce or merge operational parts before hosting, not after |
| No evidence of demand | B3 | Do not start B3 without the beta result |

## 5. Research needed before B2

- AI cost per active user, based on measured usage.
- EU hosting options and their real monthly cost.
- Legal points in [`discovery/research.md`](discovery/research.md) §5.6.
- How to measure retention in a small beta.
