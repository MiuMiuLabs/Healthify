# Decision log

The source of truth for decisions about Healthify.

Status vocabulary, from the founders' brief: **Idea** → **Hypothesis** → **Finding** → **Recommendation** → **Proposed** → **Approved**, or **Rejected** / **Superseded**. Only the founders move an item to Approved.

## Approved

| ID | Date | Decision | Consequence |
|---|---|---|---|
| D1 | 2026-12-09 | The MVP is portfolio-first: AI-engineering depth and demo quality weigh most; commercial validation comes second. | MVP candidates are scored with portfolio-first weights. |
| D2 | 2026-12-09 | Time budget: about 4–6 weeks part-time, roughly 10–15 hours per founder per week. | About 80–180 person-hours in total: a very narrow MVP, about one week of discovery, a lean harness. **Amended by D14:** the budget grows beyond 80–180 hours. |
| D3 | 2026-12-09 | Start with nutrition and food logging plus nearby food discovery; fitness and community come later. | Foundations must extend to activity and social data without building those features now. **Amended by D13:** the step counter is in scope; community features still come later. |
| D4 | 2026-12-09 | International market, English UI. | International data sources and competitors. **Amended by D9:** Greece is the first market; the UI stays English. |
| D5 | 2026-12-09 | On one founder's machine the Claude Code sandbox stays on, and `gh`, `git ls-remote/fetch/pull/push/clone`, `docker`, `npm` and `uv` run outside it (user-level setting). | Claude can run remote Git operations and container and package tooling, each with approval. Narrow the list in Phase 3 once the stack is chosen. Extended to both founders by D7. |
| D6 | 2026-12-09 | GitHub Flow: no commits or pushes to `main`; short-lived `<type>/<description>` branches; pull requests reviewed by the other founder; squash merge; branch deleted after merge; release tags on `main`. | The first two commits went straight to `main` while the repository was empty; history stays as it is. GitHub Free has no branch protection for private repositories, so a `.githooks/pre-push` hook and Claude Code deny rules enforce the rule until P5 is decided. Proposed by one founder; confirmed by the other founder's review of the pull request that adds it. |
| D7 | 2026-12-09 | The shared Claude Code setup lives in the repository: `.claude/settings.json` (sandbox, permission rules, credential protection, attribution off) and `.claude/hooks/guard.py`. Secrets never enter the repository. | Both machines get the same protections with `git pull`; changes go through pull requests. Only settings that Claude Code ignores in project scope stay per user (for example `sandbox.network.strictAllowlist`). Setup steps: `docs/setup.md`. Same approval path as D6. |
| D8 | 2026-12-12 | Everything in the repository and in the system is written in English: code, docs, commit messages, pull requests, identifiers, and any text the application and its tooling produce. Conversation with the founders stays in Greek. (Was P1.) | Applies to every file and message committed from now on. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D9 | 2026-12-12 | Greece is the first market. International expansion follows later. The UI is English in Greece too. Amends D4. | Food data, venue data and competitors are assessed for Greece first; the data model must not assume a single country. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D10 | 2026-12-12 | Google Places is the provider for nearby venue search. | Creating a Google Cloud project, an API key or billing still needs separate approval, and the key never enters the repository. Free-tier caps and field masks are checked before any use. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D11 | 2026-12-12 | The product runs locally for the two founders only, with no customers, and the AI model is reached through the founders' own Claude Code sign-in. If it goes to production, it uses an API key instead. | No hosted deployment and no outside users. A production move is a separate decision. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D12 | 2026-12-12 | The client is a Flutter mobile app for iOS and Android. The phone reaches the founder's laptop stack through WireGuard, after pairing the device. Supersedes P8. | Native sensor access becomes possible (step counter). The founders have a Mac for iOS builds; this corrects the earlier statement that neither founder has macOS (`discovery/mvp-candidates.md` §6, P8 notes). Pairing, TLS inside the tunnel and access outside the local network are open points ([`architecture/README.md`](architecture/README.md)). Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D13 | 2026-12-12 | Scope is the full product vision in [`discovery/round2-discussion-mobile-ai.md`](discovery/round2-discussion-mobile-ai.md) §5, not only candidate C: onboarding with BMI and calorie target, weekly meal plan, daily calorie counter, ingredient substitution with RAG and a fallback to nearby shops and restaurants, step counter, grounded food logging and nearby venues. Each flow is reachable both through chat and as a manual in-app flow. Features are built one at a time, each on its own branch with tests and QA. Supersedes P7. Amends D3. | Build order is still open. Community features still come later. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D14 | 2026-12-12 | The time budget grows beyond D2. No new cap is set. Amends D2. | Progress is measured per finished feature, not against a fixed number of hours. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D15 | 2026-12-12 | Microservices architecture: the backend is split into separate services, each in its own container (currently gateway, ai-brain, mcp-tools, nutrition, places, user-log), and each service owns its own database. The product's own MCP server is the `mcp-tools` service, which ai-brain calls for tools. Supersedes P6. | Matches the drafts in pull request #5. Cross-service contracts are defined before each feature that spans services. P3 does not cover the product's MCP server. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D16 | 2026-12-12 | Three more services join D15: profile (onboarding, BMI, calorie target), meal-plan (weekly plan, tick, replace, substitution) and activity (steps and step goal). user-log stays the only record of calories eaten; meal-plan writes a log entry there when a meal is ticked or replaced. Extends D15. | Matches the architecture drafts (diagrams 02, 11, 12–16). Approved by one founder; confirmed by the other founder's review of the pull request that records it. |
| D17 | 2026-12-12 | Every service that stores data uses PostgreSQL, one instance per service in its own container, with its own user and network. RAG retrieval lives only in nutrition, using the pgvector extension in nutrition's own PostgreSQL, not a separate vector database. places, ai-brain, mcp-tools and gateway have no database. | One engine to learn, migrate and back up; vector search and SQL filters (for example calories and ingredients) run in one query; recipes and embeddings stay consistent in one transaction. Revisit a dedicated vector database only if measured search latency or data size requires it; the switch stays inside nutrition. The pgvector claims (HNSW index, filtered queries) are to be verified with sources before implementation. Recipe source and embedding model are still open. Approved by one founder; confirmed by the other founder's review of the pull request that records it. |

## Proposed (awaiting founder approval)

| ID | Proposal | Notes |
|---|---|---|
| P2 | No AI attribution in commits or pull requests. | Restates the founders' policy (brief §11.6); `attribution` in `.claude/settings.json` turns off Claude Code's defaults. |
| P3 | No MCP servers for now. | GitHub through `gh` and git; research through built-in web tools. Revisit when a concrete need appears. Development tooling only; the product's own MCP server is D15. |
| P4 | Claude may run remote operations (`gh`, `git fetch/pull/push`) through the sandbox exclusions, each with approval. Push, merge and governance changes need explicit approval per action. | Depends on D5. |
| P5 | Choose GitHub governance in Phase 3: make the repository public early (free rulesets, secret scanning, push protection, CodeQL), buy a Team plan, or rely on conventions plus CI. | Verified on 2026-12-09: the organization is on GitHub Free, so a private repository has no rulesets or protected branches, and no secret scanning, push protection or code scanning without paid add-ons. |
| P9 | The MVP runs only with the founders' own data and synthetic data; no public sign-up before an explicit-consent flow and a DPIA. | GDPR Art. 9 risk; see research §5.1 and mvp-candidates §7. |

## Superseded

| ID | Proposal | Superseded by |
|---|---|---|
| P6 | Architecture direction to evaluate in Phase 3: modular monolith with domain modules (nutrition, places/discovery, profile/goals, AI orchestration), API-first, provider abstractions. | D15 |
| P7 | MVP is candidate C, "Log + Next Meal": grounded text logging with a published evaluation (slice 1), "what's next" from the user's usual meals (slice 2), nearby chain dishes as a time-boxed stretch (slice 3). Checkpoint after slice 1; fallback is candidate A. | D13 |
| P8 | The MVP is a web app or PWA; native apps come later. | D12 |

## Open questions

Round 2 questions for both founders are in [`discovery/mvp-candidates.md` §8](discovery/mvp-candidates.md#8-decisions-requested-round-2). In short:

- Build order of the D13 features.
- Recipe source and embedding model for RAG (D17).
- Which primary target user (H1 or H2)?
- Which stack do the founders want to showcase? What is the monthly budget for LLM APIs and hosting?
- Repository visibility and GitHub plan (P5).
- To do (research, TBD): find Greek-language and Greece-specific sources for food composition data and venue data (D9). The built-in `WebSearch` tool only works from the US, so a `researcher` run needs named Greek sources or sites in its prompt. Owner and date: TBD.
