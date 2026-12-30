# Roadmap A: fast MVP

Status: **Approved** (D31 in [`decision-log.md`](decision-log.md)). Decisions listed as "needed first" under a milestone stay open until they are recorded there.
Date: 2026-12-17

Roadmap A turns the approved build order (D19) into milestones with a clear goal, scope, contracts, tests and exit criteria for each. Roadmap B (long-term vision) is a separate document: [`roadmap-b.md`](roadmap-b.md).

## 1. Inputs (approved)

| Input | Source |
|---|---|
| Portfolio-first MVP: AI-engineering depth and demo quality weigh most | D1 |
| Scope: the full vision, built one feature at a time, each with tests and QA; every flow both manual and through chat | D13 |
| No hour cap; progress measured per finished feature | D14 |
| Primary user H1 (people who already track calories), secondary H2 (eat out often), H3 (technical reviewers) always applies | D18 |
| Build order 1–7, WireGuard pairing between 1 and 2 | D19 |
| Architecture and stack | D12, D15–D17, D20, D27; ADRs 0001–0004 |
| Local only, founders' own and synthetic data, 0 EUR budget | D11, D21, D25 |

## 2. Product goal and metrics

**Goal (Approved, D31):** a founder can install the app on their own phone, set a calorie target, log a day of eating by hand and through chat with numbers that are provably right, and see steps next to calories; and a technical reviewer can verify how it is built.

Classic product metrics (retention, revenue) do not apply: there are two users and no customers (D11). The metrics measure demo quality and engineering evidence instead.

**North Star (Approved, D31):** number of D19 features that meet the Definition of Done (§4) and pass their end-to-end demo script on a real phone.

| Metric | Measures | Target (Approved, D31) |
|---|---|---|
| Grounded logging accuracy | Share of test meals where the logged kcal match the food database within ±10% | ≥ 95% on a fixed evaluation set of ≥ 50 meals (synthetic and founders' own, D25); approved separately as D29 |
| Unsupported numbers | Numbers shown in chat that do not come from a service (architecture README, assumption 6) | 0 in the evaluation set |
| Manual-flow parity | Each chat flow has a manual flow calling the same endpoint (D13) | 100% of shipped flows |
| Demo script pass | Scripted end-to-end run on a physical phone over WireGuard | Passes for every shipped feature |
| Quality gates | ruff, pyright strict, pytest, Schemathesis green on `main` | Always green |
| Cost | Money spent on LLM APIs or hosting | 0 EUR (D21) |

The targets are agreed goals, not evidence-based figures. The evaluation set itself is fixed in M5's spec, approved before M5 code starts.

## 3. Capacity and cadence

- Two founders, part-time. D2's 10–15 hours per founder per week is used as a working estimate; D14 removed the cap.
- Iterations of two weeks. Plan to about 70% of available time; the rest absorbs reviews, spikes and surprises.
- Every milestone ends with a demo between the founders and a short retrospective note in the pull request.
- No dates are committed in this draft; progress is measured per finished feature (D14). The order follows D19.

## 4. Definition of Done (every milestone)

- [ ] Short spec (template in §8) merged before code starts.
- [ ] Contracts between services written as OpenAPI and reviewed before implementation (D15).
- [ ] Manual flow works; chat flow too once ai-brain exists (from M5).
- [ ] Unit and integration tests against real PostgreSQL (testcontainers); Schemathesis on every changed API; no mocks presented as real integrations.
- [ ] ruff, pyright strict and pytest pass; pre-commit clean.
- [ ] Demo script passes on a physical phone.
- [ ] Docs updated in the same branch (architecture README, diagrams, decision log if a decision was made).
- [ ] Pull request reviewed by the other founder, squash-merged (D6).

## 5. Milestones

Now / Next / Later view:

| Horizon | Milestones |
|---|---|
| **Now** | M0 Foundation, M1 Onboarding (walking skeleton) |
| **Next** | M2 Pairing and login, M3 Calorie counter and manual logging, M4 Step counter, M5 Chat with grounded logging → **v0.1.0 demo** |
| **Later** | M6 Weekly meal plan, M7 Ingredient substitution with RAG, M8 Nearby shops and restaurants → v0.2.0, v0.3.0 |

```mermaid
---
title: Healthify Roadmap A - milestones
---
flowchart LR
  M0["M0 Foundation<br/>repo, CI, Compose, spikes"] --> M1["M1 Onboarding<br/>gateway + profile"]
  M1 --> M2["M2 Pairing and login<br/>WireGuard + Keycloak"]
  M2 --> M3["M3 Counter and manual log<br/>user-log + nutrition"]
  M3 --> M4["M4 Step counter<br/>activity"]
  M3 --> M5["M5 Chat, grounded logging<br/>ai-brain + mcp-tools"]
  M4 --> R1(["v0.1.0 demo"])
  M5 --> R1
  R1 --> M6["M6 Weekly meal plan<br/>meal-plan"]
  M6 --> M7["M7 Substitution with RAG<br/>nutrition + pgvector"]
  M7 --> M8["M8 Nearby shops and restaurants<br/>places + Google Places"]

  classDef service fill:#dbeafe,stroke:#1d4ed8
  classDef release fill:#dcfce7,stroke:#15803d
  classDef later fill:#f3f4f6,stroke:#6b7280,stroke-dasharray:4 3
  class M0,M1,M2,M3,M4,M5 service
  class R1 release
  class M6,M7,M8 later
```

M4 and M5 both depend only on M3, so the two founders can build them in parallel against agreed contracts.

### M0 Foundation (before feature 1)

- **Goal:** everything a feature needs exists, so M1 is only feature work.
- **Spec:** [`specs/m0-foundation.md`](specs/m0-foundation.md).
- **Decisions needed first:** none; P5 settled by D28 (public repository, GitHub Actions). The repository is public since 2026-12-30 (D36), after a history scan for secrets and personal data and the removal of the personal email addresses it found (D34, method D35).
- **Scope:** uv workspace with `common` package; Docker Compose skeleton; pre-commit, ruff, pyright, pytest with testcontainers; CI on pull requests if decided; library versions verified (D20); narrow the D5 sandbox list (open question); local secrets handling for databases and Keycloak (never in the repository, D7); backup approach for the per-service databases.
- **Spikes (time-boxed, branch type `spike/`):** TLS inside the tunnel on iOS and Android; Claude Agent SDK sign-in inside a container (ADR 0004); memory use of one PostgreSQL per service plus Keycloak on the founders' laptops (ADR 0001, 0003).
- **Exit:** `docker compose up` starts an empty service with health check; quality gates green in CI, or in local pre-commit if no CI is chosen; spike results recorded as Findings.

### M1 Onboarding, walking skeleton (feature 1)

- **User story (H1):** as someone who tracks calories, I enter height, weight, age, sex, activity level and goal, and see my BMI and daily calorie target, so I know my budget.
- **Services:** gateway, profile (+ its PostgreSQL). Diagrams 02, 11, 17.
- **P0:** profile create/read/update; BMI and target computed by profile with a cited formula; Flutter onboarding screen; Dart client generated from OpenAPI.
- **Non-goals:** login (M2), chat, meal plan.
- **Contracts:** app ↔ gateway ↔ profile (OpenAPI).
- **Tests:** unit tests for BMI and target with published reference values; integration test with real PostgreSQL; Schemathesis on profile.
- **Exit:** walking skeleton sequence (diagram 17) runs on a phone on the same network.

### M2 Pairing and login (infrastructure step, D19)

- **Goal:** only a paired phone and a logged-in user reach the stack.
- **Scope:** WireGuard pairing by QR (diagram 7); Keycloak with PKCE from Flutter, token check in gateway (diagram 18; D20: Keycloak before feature 2); profile keyed by the Keycloak user id.
- **Decisions needed first:** TLS spike result (M0); how the gateway proves itself to services (assumption 17) → new ADR; user and device records after Keycloak (open point) → new ADR.
- **Tests:** request without token rejected; unpaired device cannot reach gateway; expired token refused.
- **Exit:** M1 demo repeated over the tunnel with login.

### M3 Daily calorie counter and manual food logging (feature 2)

- **User story (H1):** I search a food, enter grams, and see my remaining calories for today.
- **Services:** user-log, nutrition (+ PostgreSQL each). Remaining budget computed by services, never by a model (assumption 14).
- **Decision needed first:** food composition source for Greece (open question; `researcher` run with named Greek sources) → decision row.
- **Tests:** counter arithmetic; a repeated log request does not double-count; search results traceable to the source dataset.
- **Exit:** one full day logged by hand; totals match a hand calculation.

### M4 Step counter (feature 3)

- **User story (H1):** I see today's steps next to my calories.
- **Services:** activity (+ PostgreSQL). HealthKit and Health Connect on the phone (diagram 16).
- **Decision needed first:** sync trigger (assumption 15).
- **Tests:** sync is idempotent (same day sent twice gives the same total); permissions denied path.
- **Exit:** steps from a real phone on both platforms, or one platform with the other recorded as a known gap.

### M5 Chat with grounded food logging (feature 4) → v0.1.0

- **User story (H1):** I type "two eggs and a slice of toast" and get a confirm card with numbers from the food database; nothing is saved until I confirm.
- **Services:** ai-brain (headless Claude Agent SDK, D27), mcp-tools. Diagrams 05, 06, 08, 10.
- **Decisions needed first:** Agent SDK spike result (done, [`spikes/s3-claude-sign-in.md`](spikes/s3-claude-sign-in.md); own token per founder, D37); what data the session sends to Anthropic, given D25 (privacy note in the spec).
- **P0:** pending entry, confirmed through the gateway, not through the AI (assumption 5); degraded mode when the sign-in expires (diagram 10).
- **Evaluation (H3 showcase):** fixed set of ≥ 50 meals with expected values; accuracy and unsupported-number metrics from §2; results published in the repository.
- **Exit:** evaluation targets met; v0.1.0 release checklist (§7) passes; tag `v0.1.0` on `main`.

### M6 Weekly meal plan (feature 5)

- **Services:** meal-plan (+ PostgreSQL). Diagrams 12, 14, 15.
- **Decisions needed first:** meal-plan → user-log write contract (ADR 0001), with idempotency keys (D30).
- **Exit:** a week is generated within the target; ticking a meal updates the counter exactly once, also on retry.

### M7 Ingredient substitution with RAG (feature 6)

- **Services:** nutrition with pgvector (D17). Diagram 13.
- **Decisions needed first:** recipe source and embedding model (open, D17) → new ADR; pgvector claims verified with sources.
- **Evaluation:** retrieval quality on a fixed query set (recall@k), published like M5.

### M8 Nearby shops and restaurants (feature 7, H2)

- **Services:** places, Google Places (D10). Diagram 09.
- **Decisions needed first:** Google Cloud project and billing approval (D10); location precision sent to Google (GDPR open point); Places content storage terms re-checked (assumption 11).
- **Exit:** restaurant picks filtered by remaining budget; Google failure path works.

## 6. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Operational load of nine services, one PostgreSQL each, plus Keycloak | Slow features, laptop memory | M0 memory spike done: it fits, 6 GB limit for the full stack (D38); add services only when a feature needs them (D19) |
| TLS in the tunnel blocked by iOS/Android | Phone cannot call the gateway | M0 spike; result required before M2 |
| Claude sign-in inside a container fails or expires often | Chat unusable | M0 spike; degraded mode in M5; manual flows always work |
| Terms-of-service risk of a personal subscription (ADR 0004) | Access could be restricted | Accepted for local stage (D21); provider kept behind ai-brain |
| No Greek food composition source | Counter and grounding inaccurate for Greek food | Research before M3; fall back to an international source with known gaps |
| One shared Claude account may not allow two sessions at once | Parallel M4/M5 work and two stacks blocked | Resolved: each founder uses their own account and token (D37) |
| Health data leaves the laptop through the AI session | Privacy and GDPR exposure | Only founders' own and synthetic data (D25); document what is sent in M5 spec |
| Demo only works on the home network | Weak demo away from home | Accepted for v0.1.0; remote access deferred to v0.2.0 or later (§9) |
| Making the repository public exposes all history | Leaked secret or personal data | History scan before the switch (§9) and personal email addresses removed (D34, D35), both done 2026-12-30; secret scanning and push protection on since the switch (D36) |

## 7. v0.1.0 release checklist (local demo, no hosting)

Pre-release:
- [ ] M0–M5 meet the Definition of Done; `main` quality gates green.
- [ ] Alembic migrations run from an empty database for every service.
- [ ] Evaluation results for M5 committed and reproducible with one command.
- [ ] No secrets, tokens or real personal data in the repository (D7, D25).
- [ ] Clean-machine setup tested by the founder who did not write it (`docs/setup.md`).

Release:
- [ ] Fresh `docker compose up` on each founder's laptop; health checks green.
- [ ] Pair a phone, log in, run every demo script (M1–M5) on iOS and Android; any platform gap accepted in M4 is listed in the release notes.
- [ ] Expire the Claude sign-in and check degraded mode.

After release:
- [ ] Tag `v0.1.0` on `main`; release notes list known gaps.
- [ ] Record lessons and update Roadmap A for M6–M8.

Rollback: a release is a tag on a local stack; if a demo script fails, fix forward on a branch and re-tag `v0.1.1`.

## 8. Feature spec template (one per milestone, before code)

```markdown
# Spec: <feature>
Status: Proposed
- Problem and user (H1/H2/H3)
- Goals (measurable) and non-goals
- User stories, including error and empty states
- Requirements: P0 / P1 / P2, each with Given/When/Then acceptance criteria
- Services touched and contracts (OpenAPI links)
- Decisions or ADRs needed before code
- Test plan: unit, integration (real PostgreSQL), contract (Schemathesis), end-to-end demo script, evaluation if AI
- Open questions, each with who answers
```

## 9. Founder answers and open questions

Answers from one founder on 2026-12-17 (translated from Greek); the other founder's review of the pull request that adds this roadmap confirms them:

1. v0.1.0 is cut after M5 (features 1–4); features 5–7 follow as v0.2.0 and v0.3.0 ("yes").
2. Grounded logging accuracy target approved as D29 (one founder on 2026-12-17; the other confirms by reviewing the pull request that records it): at least 95% of evaluation meals within ±10% kcal. "Grounded logging accuracy" means: for a meal described in chat, the system picks the right food and amount, so the logged kcal match what a person would log by hand from the same food database. It does not measure how accurate the food database itself is. The North Star and the other targets in §2 are approved as written (D31).
3. M4 and M5 run in parallel, one founder each ("yes").
4. CI: the repository becomes public so that GitHub Actions and GitHub's free security features can be used ("we will make the repo public to get GitHub's CI"). Recorded as D28 (was P5); done on 2026-12-30 (D36). Before the switch: check the full Git history for secrets and personal data, because everything becomes visible, including old commits.
5. Remote access for demos away from home is deferred to v0.2.0 or later ("in v2, later").
