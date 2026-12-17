# MVP candidates (Phase 2)

Status: **Phase 2 draft, partly superseded, kept as history** (Phase 2 closed 2026-12-17, D26) · Date: 2026-12-09 · Builds on [`research.md`](research.md). `[Rn]` cites source *n* in research.md.

> **Note 2026-12-17:** the founders chose differently on several points, recorded in the decision log: platform Flutter mobile app (D12, not §6), scope the full product vision rather than candidate C (D13; P7 superseded), time budget without a cap (D14), Greece first (D9, amends D4 in §1), target users H1 then H2 (D18), build order (D19), stack (D20), LLM and hosting budget 0 EUR (D21). The demo data policy in §7 item 3 is now Approved as D25. This document is kept as the reasoning behind those choices; its effort estimates assume candidate C and a web app.

## Summary

- **Recommendation:** build candidate **C, "Log + Next Meal"**, thin and in three slices:
  1. grounded text logging with a published evaluation;
  2. "what's next" suggestions from the user's own meals;
  3. nearby chain dishes, as a time-boxed stretch.
- **Scores.** C scores highest under the proposed portfolio-first weights (4.10 of 5) and under two other weightings. When effort dominates, A edges ahead (§3).
- **Graceful degradation.** C's first slice *is* candidate A. A checkpoint after slice 1 decides whether to continue or to ship A.
- **Not recommended as the MVP:**
  - **B, "Near Me Within Budget", standalone.** The niche is crowded and dish-level data is the critical risk [R10–R17].
  - **D, "Estimation Lab".** It is not a product, but its evaluation harness becomes part of C.
- **Effort.** C's committed scope needs about 90–135 founder-hours, which is the upper half of D2. At the lower half, ship A and move slice 2 to the first post-MVP step.

## 1. Constraints

- **From the decision log:**
  - D1: portfolio-first.
  - D2: about 80–180 person-hours over 4–6 weeks.
  - D3: nutrition and logging plus nearby food first; extensible to fitness and community.
  - D4: international market, English UI.
- **Assumption:** about 20–30 of D2's hours go to discovery, reviews and setup. That leaves roughly **50–150 hours for building**.
- **Assumption:** estimates are founder-hours with AI-assisted development: Claude Code writes much of the code, and the founders direct, review, test and label data. The estimates are rough (±30%) and will be redone in Phase 3, once the stack is chosen.

## 2. Candidates

### A. Grounded Food Log

**Pitch:** log meals in free text. Every number comes from a reference database, uncertainty is visible, and an accuracy report is published.

**Flow:**
1. The LLM parses the text into items and portions, constrained by a schema.
2. Retrieval searches USDA FDC, plus Open Food Facts for packaged foods.
3. The LLM picks among the retrieved candidates, or abstains.
4. The user confirms or edits portions.
5. Code computes totals against target ranges that the user sets.

**AI engineering shown:** structured outputs, retrieval and grounding, abstention, and layered evaluation against an LLM-only baseline [R50–R52].

**Data:** free and licensed: USDA FDC (CC0), Open Food Facts (ODbL), Ciqual [R23, R25, R30].

**Effort:** 65–95 h.

**Risks:**
- The category is a commodity [R3].
- Coverage of mixed dishes outside the US is unknown.
- Portion size dominates the error [R45, R47].

### B. Near Me Within Budget (standalone)

**Pitch:** tell the app what is left of today's targets. It lists nearby dishes that fit, with sources and ranges.

**Flow:**
1. The user types the remaining targets and taps "near me".
2. The app finds nearby outlets and the dishes that have official nutrition data.
3. Code filters and ranks the dishes.
4. The LLM writes an explanation, limited to computed values. The app abstains where no reliable data exists.

**AI engineering shown:** a workflow with tool calls, ranking, constrained explanation, abstention.

**Data:** this is the critical risk.
- Official dish data comes mainly from US chains with 20 or more locations [R40]. England requires calories only, and only from large businesses [R42]. The EU has no general requirement [R41].
- Even official values are about ±20% off [R16, R17].
- Google Places content cannot be stored or indexed [R34]. Overture and FSQ OS Places can be, but they have no menus [R36].

**Effort:** 80–130 h, highly uncertain: data has to be collected per chain and per city.

**Risks:**
- At least eight apps already do this [R10–R14].
- Without logging, users type their remaining targets by hand, which gives them little reason to come back.

### C. Log + Next Meal (integrated, thin): recommended

**Pitch:** log what you ate with grounded numbers, then see what to eat next to stay within today's targets, starting from your own usual meals.

**Flow:**
1. A's logging pipeline.
2. Code computes the remaining targets.
3. Candidates come from two places:
   - the user's usual meals;
   - meals the LLM proposes, which pass through the same grounding pipeline, so every suggested number comes from the database.
4. Code applies hard filters and ranks the candidates.
5. The LLM writes an explanation, limited to computed values and checked in code.

**Stretch:** nearby chain dishes from a curated official dataset in one demo area.

**AI engineering shown:** everything in A, plus a propose-and-verify workflow, deterministic ranking, faithfulness checks and recommendation evaluation [R53, R58].

**Data:** the committed scope uses only free data. The stretch adds a small curated dataset.

**Effort:** 90–135 h committed; 120–185 h with the stretch (§4).

**Risks:** the schedule, mitigated by slices and a checkpoint; plus A's risks.

### D. Estimation Lab

**Pitch:** an open, reproducible benchmark of nutrition estimation that compares LLM-only and grounded pipelines, from meal text and optionally photos, with honest error reporting.

**Data:**
- a Nutrition5k subset (licence to confirm) [R44];
- 50–100 meals labelled by the founders;
- USDA FDC.

**Metrics:** mean absolute percentage error (MAPE), signed bias by portion size, share of meals within ±20–30%, and Bland–Altman limits of agreement [R45, R47].

**AI engineering shown:** the deepest evaluation work, but no product.

**Effort:** 50–80 h.

**Risks:** a weak demo for non-technical viewers, and no direct value to end users.

## 3. Scoring

**Criteria** (scores 1–5, higher is better; the weights are a proposal, adjust them freely):

| Criterion | Weight | 5 means | 1 means |
|---|---|---|---|
| AI-engineering depth | 30% | Grounding, workflows, evaluation and uncertainty handling are all shown | A thin wrapper around one LLM call |
| Demo strength | 20% | A reviewer gets it, and is impressed, in two minutes | Needs a long explanation |
| Effort fit | 20% | Committed scope ≤ 50 h | Clearly over budget |
| Data risk (inverted) | 15% | Free, licensed data is available | Core data is missing or legally blocked |
| User value | 15% | Strong help with a documented pain point | Little direct value |

**Effort-fit anchors:**

| Score | Committed scope |
|---|---|
| 5 | ≤ 50 h |
| 4 | ≤ 100 h |
| 3 | ≤ 150 h |
| 2 | Over 150 h, or highly uncertain |
| 1 | Clearly does not fit |

**Scores:**

| Candidate | AI depth | Demo | Effort fit | Data risk | User value | Weighted |
|---|---|---|---|---|---|---|
| A. Grounded Food Log | 4 | 3 | 4 | 5 | 3 | 3.80 |
| B. Near Me Within Budget | 4 | 5 | 2 | 2 | 4 | 3.50 |
| **C. Log + Next Meal** | **5** | **4** | **3** | **4** | **4** | **4.10** |
| D. Estimation Lab | 5 | 3 | 4 | 4 | 2 | 3.80 |

**Notes on the less obvious scores:**
- **A, demo 3:** logging is familiar, and the accuracy report is the interesting part.
- **B, user value 4:** eating out is a documented logging pain [R18, R20]. This criterion ignores differentiation, which is low (research §2.5).
- **C, data risk 4:** the committed scope uses free data; only the stretch carries curation risk.
- **D, user value 2:** it helps users only indirectly.

**Sensitivity.** Each weighting lists AI depth / demo / effort / data / value:

| Weighting | A | B | C | D |
|---|---|---|---|---|
| Proposed (30/20/20/15/15) | 3.80 | 3.50 | **4.10** | 3.80 |
| Equal (20 each) | 3.80 | 3.40 | **4.00** | 3.60 |
| User value first (15/15/20/15/35) | 3.65 | 3.45 | **3.95** | 3.30 |
| Effort first (20/15/40/15/10) | **3.90** | 3.05 | 3.80 | 3.85 |

**Inference:**
- C leads unless effort dominates the weighting; then A wins narrowly.
- The scores are judgements, not measurements. Change any you disagree with.

## 4. Recommendation: C, built in slices

### Why C

1. **The most AI engineering for the hours.** Grounding, abstention, a propose-and-verify workflow, deterministic ranking and evaluation are all on show [R50–R53].
2. **A clear differentiator.** Numbers come with provenance, uncertainty is visible, and the evaluation is published. Competitors publish no accuracy methods [R6, R8].
3. **"What's next" closes the loop** from logging to the next decision, and it needs no restaurant data.
4. **Low data risk** for the committed scope.
5. **Graceful degradation.** Slice 1 is A, and the stretch can be dropped without breaking the story.

### Slices

| Slice | Scope | Done when | Hours |
|---|---|---|---|
| 0. Skeleton | Single-user web app shell, CI, deployment, LLM provider interface, tracing | The app is deployed; CI runs the tests | 10–15 |
| 1. Grounded logging and evaluation | Free-text input; parse, retrieve, then select or abstain; editable portions; totals against targets; evaluation set and harness with an LLM-only baseline | One command produces the evaluation report, comparing grounded with LLM-only | 45–65 |
| 2. What's next | Remaining targets; usual meals plus LLM-proposed meals grounded through slice 1; hard filters; ranking; constrained explanation with a faithfulness check; about 30 labelled scenarios | Hard-constraint and faithfulness tests pass; ranking is evaluated on the scenarios | 25–40 |
| Polish | Demo script, README, public write-up of the evaluation | The demo runs end to end on seeded data | 10–15 |
| **Committed total** | | | **90–135** |
| 3. Stretch: nearby chains (time-boxed) | One demo area; curated official data for a few chains; locations from Overture or FSQ OS Places; provenance on every number; abstain where there is no official data | It stays within its time box | 30–50 |

**Checkpoint:**
- **After slice 1,** compare the hours spent with the hours left. If fewer than about 40 hours remain, polish and ship A, and make slice 2 the first post-MVP item.
- **Start slice 3** only if at least 30 hours remain after slice 2, and stop it at its time box.

### Not in the MVP

- **Photo and voice logging.** They are a commodity, and photo estimates had about 36% error in a peer-reviewed test [R45]. The evaluation harness will make adding them measurable later.
- **Barcode scanning.** Easy to add later through Open Food Facts.
- **LLM estimates for dishes at non-chain restaurants.** There is no validation evidence [R45–R47].
- **Public sign-up, notifications, native apps, coaching chat.**
- **Fitness and community** (D3).

### Success measures (Recommendation)

- **Logging:**
  - energy and macronutrient MAPE and signed bias, grounded against LLM-only on the same evaluation set;
  - retrieval top-k hit rate;
  - abstention rate;
  - latency p50 and p95;
  - cost per logged meal.

  **Hypothesis:** grounded beats LLM-only on energy MAPE. Publish the result either way.
- **Next meal:**
  - a 100% pass rate on hard constraints;
  - 100% explanation faithfulness, meaning every number in an explanation equals a computed value. Code and tests enforce both;
  - ranking agreement with the labelled scenarios.
- **Targets:** set the numeric targets in Phase 3, after a first baseline.

### Main risks

| Risk | Effect | Mitigation |
|---|---|---|
| Time overrun | Incomplete MVP | Slices, the checkpoint, cut lines; fall back to A |
| Poor USDA coverage of non-US mixed dishes | Wrong matches | Measure it in the evaluation; split dishes into ingredients; add Ciqual |
| Portion estimation | Large errors [R45, R47] | Editable portions, standard portion tables, ranges, error reported by portion size |
| LLM cost and latency | A slow or costly demo | A small model for parsing, caching, cost measured per meal |
| Health-data compliance | Legal exposure | Demo with the founders' own or synthetic data; no public sign-up (§7) |
| Chain data terms (stretch) | Legal exposure | Curate a few chains by hand with citations; check each chain's terms; no scraping at scale |

### Extension points (D3)

- **Activity data.** Meals, items, targets and log events form a time series that activity data can join later, for example targets adjusted for exercise.
- **Community.** Usual meals and recipes are natural units to share later.
- **Data model.** Phase 3 designs it to allow both. Nothing is built for them now.

## 5. Target-user hypotheses

| ID | Hypothesis | Evidence | How to test cheaply |
|---|---|---|---|
| H1 (recommended primary) | Adults who already track calories or macros for a goal, such as fat loss or muscle gain, are frustrated by slow or inaccurate logging and want to know what to eat next to hit their targets. | Logging burden drives dropout [R18, R19]; database complaints [R21]; app estimates miss by a third [R9, R45] | 3–5 short conversations with people who track; the founders use the app themselves; measure time to log and edits per meal |
| H2 | People who often eat out or order in want a quick choice that fits their targets. | Eating out is among the hardest things to log [R18, R20]; delivery apps do not rank by calories [R15]; several small apps target this, with modest traction [R10–R14] | In the same conversations, ask how often meals out are chosen by macros; check data coverage in the demo area |
| H3 (portfolio audience) | Under D1, the first real audience is technical reviewers: recruiters, hiring managers and engineers. They value a live demo, an honest evaluation report and clean, tested architecture. | Follows from D1; an assumption, not research | Show the slice 1 demo and report to 3–5 engineers and collect feedback |

**Inference:** C's committed scope serves H1 and H3. H2 matters only for the stretch or for B.

## 6. Platform (Recommendation): web app or PWA

> **Correction 2026-12-12:** the founders do have a Mac, so the macOS reasoning below no longer applies. The platform is now a Flutter mobile app (D12 in the decision log); this section is kept as history.

**Why:**
- **One codebase**, and the demo is a link: no app-store review.
- **No macOS on either founder's machine** (Phase 1 audit; the co-founder runs the same OS). iOS builds would need macOS or paid cloud builds.
- **Browsers provide geolocation and camera access** with user permission, which is enough for slice 3 and for later photo logging.

**Trade-off:** less native polish and fewer background features than mobile apps. Revisit after the MVP.

The stack is a Phase 3 decision.

## 7. Regulatory guardrails for the MVP (Recommendation)

This is not legal advice; see research §5.

1. **Wellness positioning.**
   - Document the intended purpose: general wellness and healthy-eating information.
   - Keep disease terms out of the UI, the marketing and the prompts.
   - Give no advice for diagnosed conditions [R64].
2. **Data minimisation.** Users enter target ranges. The app asks for no health conditions and infers none [R60–R62].
3. **Demo data policy.** Use only the founders' own data and synthetic data. Allow no public sign-up before an explicit-consent flow (GDPR Art. 9(2)(a)) and a DPIA [R60–R63].
4. **AI disclosure.** Label AI-generated content clearly in the UI [R65].
5. **Location** (slice 3 only).
   - Ask for it only when the user taps "near me".
   - Use coarse location or a typed area, and keep no history.
   - Send only rounded coordinates to third parties [R67–R69].
6. **Allergens.** Never infer or promise allergen information, and say so in the UI [R41].
7. **Providers.** Check the LLM provider's data-retention and training settings, and process data in the EU where possible.
8. **Licences.**
   - Credit USDA FDC.
   - Follow ODbL for Open Food Facts.
   - Credit Overture or FSQ OS.
   - Check each chain's terms before curating its data.

## 8. Decisions requested (Round 2)

Answers as of 2026-12-17: Q1 → D13; Q2 → D14; Q3 → D18; Q4 → D12; Q5 → D11 and D25 (was P9); Q6 → Greece first (D9); nearby venues are feature 7 (D19); Q7 → stack D20, LLM and hosting budget 0 EUR through the Claude Code subscription (D21). Phase 2 closed on 2026-12-17 (D26).

1. **MVP:** C (recommended), A, B, D, or a variant. Adjust the weights or scores in §3 if needed.
2. **Time commitment:** the upper half of D2, which allows C, or the lower half, which means A, with slice 2 after the MVP.
3. **Primary target user:** H1 (recommended) or H2.
4. **Platform:** web app or PWA (recommended), or mobile.
5. **Demo data policy:** founders' own and synthetic data only, with no public sign-up for the MVP (recommended).
6. **Stretch area:** if slice 3 happens, which city or market to cover.
7. **Inputs for Phase 3:** the stack and skills each founder wants to showcase, and a monthly budget for LLM APIs and hosting.
