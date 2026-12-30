# ADR 0003: Use Python with FastAPI for every service, and Keycloak for identity

Status: Approved (records D20 in [`../decision-log.md`](../decision-log.md); this ADR adds context, no new decision)
Date: 2026-12-17

## Context and problem statement

ADR 0001 splits the backend into nine services. They need one language and a shared toolchain, so two part-time founders can move between services, and an identity provider for the Flutter app (ADR 0002). The AI and RAG work (ai-brain, mcp-tools, nutrition) is central to the portfolio (D1).

## Decision drivers

- One language across all services, with a shared `common` package.
- Python has the strongest ecosystem for LLM, MCP and RAG work.
- Typed, contract-first APIs: OpenAPI generated from code, Dart client generated from OpenAPI.
- Standard, self-hosted login with no paid identity service (D21).
- Tests against real dependencies, not mocks (working rules in `CLAUDE.md`).

## Considered options

Language and framework:

1. TypeScript services (assumed in the first architecture drafts).
2. Python with Django and Django REST Framework (listed for completeness, not discussed by the founders).
3. Python with FastAPI (chosen).

Identity:

- a. Custom auth in the gateway with device credentials (the first architecture drafts).
- b. Hosted identity such as Auth0 or Firebase Auth: an external service, possible cost, and user data leaves the laptop (listed for completeness, not discussed by the founders).
- c. Keycloak, a self-hosted OIDC provider (chosen).

## Decision outcome

Python and FastAPI for every service, in one uv workspace. Data access with psycopg 3, SQLAlchemy 2.0 (async) and Alembic; pgvector in nutrition (ADR 0001). Keycloak as the OIDC provider: the app uses Authorization Code + PKCE (`flutter_appauth`), and the gateway verifies tokens with PyJWT against Keycloak's JWKS. Between services: httpx with tenacity retries. Quality: ruff, pyright (strict), pytest with anyio and testcontainers, Schemathesis, pre-commit. Operations: pydantic-settings, structlog, OpenTelemetry, uvicorn, Docker Compose. Procrastinate and a cache are added only when a feature needs them. The full list is D20.

## Consequences

Good:

- One language and toolchain; the AI services use first-class Python SDKs (ADR 0004).
- OpenAPI is the contract between app and backend, checked by Schemathesis.
- Login follows a standard protocol; our code handles no passwords.

Bad:

- Keycloak is heavy (a JVM container plus its own PostgreSQL) on a laptop already running one PostgreSQL per service. Spike S1 measured about 0.7 GiB for Keycloak under load with a 1 GiB limit ([`../../spikes/s1-memory/README.md`](../../spikes/s1-memory/README.md)); the full stack has a 6 GB limit (D38).
- Async SQLAlchemy and strict pyright have a learning curve.
- tenacity retries repeat cross-service writes, so those writes depend on idempotency keys (D30).

Risks:

- Library versions are not verified yet; D20 requires that before implementation.
- How the gateway proves itself to internal services is still open ([`../architecture/README.md`](../architecture/README.md), assumption 17).

## Confirmation

- Walking skeleton (feature 1): `docker compose up` starts gateway and profile with database, config, logging and health checks; ruff, pyright and pytest pass.
- Before feature 2: the Flutter app logs in through Keycloak with PKCE, and the gateway rejects a request without a valid token.

## Sources

- [`../decision-log.md`](../decision-log.md): D1, D20, D21, D30 (was P10)
- ADR 0001, ADR 0002, ADR 0004
- [`../architecture/README.md`](../architecture/README.md): assumptions 1, 16, 17; diagram 18 (login sequence)
