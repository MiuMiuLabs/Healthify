# Decision log

The source of truth for decisions about Healthify.

Status vocabulary, from the founders' brief: **Idea** → **Hypothesis** → **Finding** → **Recommendation** → **Proposed** → **Approved**, or **Rejected** / **Superseded**. Only the founders move an item to Approved.

## Approved

| ID | Date | Decision | Consequence |
|---|---|---|---|
| D1 | 2026-12-09 | The MVP is portfolio-first: AI-engineering depth and demo quality weigh most; commercial validation comes second. | MVP candidates are scored with portfolio-first weights. |
| D2 | 2026-12-09 | Time budget: about 4–6 weeks part-time, roughly 10–15 hours per founder per week. | About 80–180 person-hours in total: a very narrow MVP, about one week of discovery, a lean harness. |
| D3 | 2026-12-09 | Start with nutrition and food logging plus nearby food discovery; fitness and community come later. | Foundations must extend to activity and social data without building those features now. |
| D4 | 2026-12-09 | International market, English UI. | International data sources and competitors. |
| D5 | 2026-12-09 | On one founder's machine the Claude Code sandbox stays on, and `gh`, `git ls-remote/fetch/pull/push/clone`, `docker`, `npm` and `uv` run outside it (user-level setting). | Claude can run remote Git operations and container and package tooling, each with approval. Narrow the list in Phase 3 once the stack is chosen. Extended to both founders by D7. |
| D6 | 2026-12-09 | GitHub Flow: no commits or pushes to `main`; short-lived `<type>/<description>` branches; pull requests reviewed by the other founder; squash merge; branch deleted after merge; release tags on `main`. | The first two commits went straight to `main` while the repository was empty; history stays as it is. GitHub Free has no branch protection for private repositories, so a `.githooks/pre-push` hook and Claude Code deny rules enforce the rule until P5 is decided. Proposed by one founder; confirmed by the other founder's review of the pull request that adds it. |
| D7 | 2026-12-09 | The shared Claude Code setup lives in the repository: `.claude/settings.json` (sandbox, permission rules, credential protection, attribution off) and `.claude/hooks/guard.py`. Secrets never enter the repository. | Both machines get the same protections with `git pull`; changes go through pull requests. Only settings that Claude Code ignores in project scope stay per user (for example `sandbox.network.strictAllowlist`). Setup steps: `docs/setup.md`. Same approval path as D6. |

## Proposed (awaiting founder approval)

| ID | Proposal | Notes |
|---|---|---|
| P1 | Everything in the repository is written in English; conversation with the founders stays in Greek. | Supports D4 and portfolio visibility. |
| P2 | No AI attribution in commits or pull requests. | Restates the founders' policy (brief §11.6); `attribution` in `.claude/settings.json` turns off Claude Code's defaults. |
| P3 | No MCP servers for now. | GitHub through `gh` and git; research through built-in web tools. Revisit when a concrete need appears. |
| P4 | Claude may run remote operations (`gh`, `git fetch/pull/push`) through the sandbox exclusions, each with approval. Push, merge and governance changes need explicit approval per action. | Depends on D5. |
| P5 | Choose GitHub governance in Phase 3: make the repository public early (free rulesets, secret scanning, push protection, CodeQL), buy a Team plan, or rely on conventions plus CI. | Verified on 2026-12-09: the organization is on GitHub Free, so a private repository has no rulesets or protected branches, and no secret scanning, push protection or code scanning without paid add-ons. |
| P6 | Architecture direction to evaluate in Phase 3: modular monolith with domain modules (nutrition, places/discovery, profile/goals, AI orchestration), API-first, provider abstractions. | No fitness or social infrastructure yet. |
| P7 | MVP is candidate C, "Log + Next Meal": grounded text logging with a published evaluation (slice 1), "what's next" from the user's usual meals (slice 2), nearby chain dishes as a time-boxed stretch (slice 3). Checkpoint after slice 1; fallback is candidate A. | See [`discovery/mvp-candidates.md`](discovery/mvp-candidates.md) §3–§4. The committed scope needs about 90–135 hours, the upper half of D2. |
| P8 | The MVP is a web app or PWA; native apps come later. | Neither founder's machine runs macOS; the demo is a link. See mvp-candidates §6. |
| P9 | The MVP runs only with the founders' own data and synthetic data; no public sign-up before an explicit-consent flow and a DPIA. | GDPR Art. 9 risk; see research §5.1 and mvp-candidates §7. |

## Open questions

Round 2 questions for both founders are in [`discovery/mvp-candidates.md` §8](discovery/mvp-candidates.md#8-decisions-requested-round-2). In short:

- Which MVP (P7), and which primary target user (H1 or H2)?
- Time commitment: the upper or the lower half of D2? This decides between C and A.
- Web app or PWA (P8), or mobile?
- Which stack do the founders want to showcase? What is the monthly budget for LLM APIs and hosting?
- Which city or market for the nearby stretch, if it happens?
- Repository visibility and GitHub plan (P5).
