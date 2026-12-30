# ADR 0001: Split the backend into microservices, each with its own PostgreSQL

Status: Approved (records D15, D16 and D17 in [`../decision-log.md`](../decision-log.md); this ADR adds context, no new decision)
Date: 2026-12-17

## Context and problem statement

Healthify's scope (D13) spans onboarding, calorie counting, food logging, meal planning with RAG substitution, step counting, nearby venues and an AI assistant that reaches every flow through chat. The product runs locally for the two founders (D11), and the MVP is portfolio-first (D1). We need a backend structure that keeps these domains separable and demonstrates engineering depth, without paid hosting (D21).

## Decision drivers

- Portfolio value: visible service boundaries, contracts and AI tool integration (D1).
- Clear ownership of data per domain, for example user-log as the only record of calories eaten (D16).
- AI tools must call the same service endpoints as the manual app flows.
- Zero hosting budget: everything must run on one laptop with Docker (D11, D21).
- Two part-time founders: limited capacity for operational overhead.

These drivers are inferred from the decisions cited; the decision log does not state why microservices were preferred over a modular monolith.

## Considered options

1. Modular monolith with domain modules (former P6).
2. Microservices sharing one database (shared tables).
3. Microservices with one shared PostgreSQL server, one database and user per service.
4. Microservices, each with its own PostgreSQL instance in its own container (chosen, D17).

## Decision outcome

Option 4. Services: gateway, ai-brain, mcp-tools, nutrition, places, user-log (D15), plus profile, meal-plan and activity (D16). Every service that stores data has its own PostgreSQL instance, user and network; places, ai-brain, mcp-tools and gateway have none. RAG lives only in nutrition, with pgvector in nutrition's PostgreSQL (D17). mcp-tools is the product's own MCP server, which ai-brain calls for tools.

Option 3 was discussed on 2026-12-17 as a lighter alternative for a single laptop; the founders kept D17 for the stronger isolation of one instance per service.

## Consequences

Good:

- Each domain can be built, tested and demoed on its own, matching the build order (D19).
- One database engine to learn, migrate and back up (D17).
- Vector search and SQL filters run in one query inside nutrition (D17).

Bad:

- No cross-service transactions. Example: ticking a planned meal updates meal-plan's database and then asks user-log to add the calories. If the second call fails, the plan says "eaten" but the counter missed it; if it is retried after a hidden success, the calories count twice.
- Mitigation (Approved, D30): every cross-service write carries an idempotency key, so a retry never writes twice. The meal-plan to user-log contract is designed before feature 5 (D19).
- More containers and memory use on one laptop: one PostgreSQL per service, plus Keycloak's (ADR 0003). Spike S1 measured 1.5 and 1.7 GiB under load for all of them on the two laptops; the choice stands, with a 6 GB limit for the full stack (D38).
- Contracts between services must be designed before every feature that spans services (D15).

Risks:

- Operational overhead slows feature delivery for a two-person, part-time team.
- The pgvector claims (HNSW index, filtered queries) are not verified yet (D17).

## Confirmation

- Feature 1 (onboarding, D19) runs end to end through gateway and profile with one `docker compose up`; Keycloak joins before feature 2 (D20).
- Each service's tests run against its own database only.
- Revisit a dedicated vector database only if measured search latency or data size requires it (D17).

## Sources

- [`../decision-log.md`](../decision-log.md): D1, D11, D13, D15, D16, D17, D19, D20, D21, D30 (was P10); P6 (superseded)
- [`../architecture/README.md`](../architecture/README.md) and its diagrams (pull requests #5, #7)
