# Spec: M0 Foundation

Status: **Approved** (reviewed and merged in pull request #2 of the new repository (D35) on 2026-12-30, as the Definition of Done in [Roadmap A](../roadmap-a.md) §4 requires). Items marked Proposed, Hypothesis or "not decided" below stay open.
Date: 2026-12-30

## 1. Problem and user

Every later milestone needs the same base: a workspace, a running service with its database, quality gates and CI. M0 builds that base once, so that M1 is only feature work. The users of M0 are the two founders and technical reviewers (H3, D18).

M0 also answers three technical questions early, while changing direction is still cheap.

## 2. Goals and non-goals

**Goals**

- A founder goes from a fresh clone to a running, healthy service by following `docs/setup.md`.
- Every pull request is checked automatically.
- The three spikes in §5 end with a recorded Finding.

**Non-goals**

- Any product feature: BMI, calorie target, onboarding screens (M1).
- Login and WireGuard pairing (M2). Spikes may use throwaway versions of both.
- Services other than `profile`. The gateway arrives with M1.
- Hosting or deployment (D11).

## 3. Requirements (P0)

| # | Requirement | Acceptance criteria |
|---|---|---|
| R1 | uv workspace with a shared `common` package: settings (pydantic-settings), logging (structlog), health checks | **Given** a fresh clone, **when** the documented setup command runs, **then** the environment is installed from the lock file and the tests can run |
| R2 | An empty `profile` service (FastAPI) with its own PostgreSQL, started by Docker Compose | **Given** a configured clone, **when** `docker compose up` runs, **then** the service reports ready. **Given** a running service, **when** its database stops, **then** readiness returns 503 while liveness stays 200, and readiness recovers when the database returns |
| R3 | Database migrations with Alembic | **Given** an empty database, **when** migrations run, **then** they finish without errors, and running them again changes nothing |
| R4 | Quality gates: ruff, pyright strict, pytest against real PostgreSQL (testcontainers), Schemathesis, pre-commit | **Given** a clean checkout, **when** the gates run, **then** all pass. No database mocks in integration tests |
| R5 | CI with GitHub Actions on every pull request, running the same gates | **Given** a pull request with a deliberate type error or failing test, **when** CI runs, **then** the check fails |
| R6 | Local secrets: values live in ignored files, and the repository holds only an example file with placeholders (D7) | **Given** a missing required value, **when** the service starts, **then** it stops with an error that names the setting and prints no secret value |
| R7 | Backup and restore for a service database | **Given** a database with test rows, **when** it is backed up, wiped and restored, **then** the same rows are back |
| R8 | Pinned library versions (D20) | Each direct dependency is checked against its official documentation or release page, and the versions are locked |
| R9 | A narrower list of commands that run outside the Claude Code sandbox (open question from D5) | The founders approve the new list as a decision-log row, and `.claude/settings.json` matches it |

`profile` is the empty service because M1 needs it first (D19).

**P1 (if time allows):** OpenTelemetry traces from `profile` shown locally. Otherwise this moves to M1.

## 4. Services and contracts

Only `profile`, with two operational endpoints. Paths are Proposed and become the convention for every service.

| Endpoint | Meaning | Responses |
|---|---|---|
| `GET /health/live` | The process runs | 200 |
| `GET /health/ready` | The service can do its work, including reaching its database | 200, or 503 when the database is unreachable |

Networks follow [diagram 03](../architecture/diagrams/03-deployment.md): the database joins only its own `data-pro` network and publishes no port. Until the gateway exists, `profile` is published on `127.0.0.1` only.

## 5. Spikes

Each spike uses a `spike/` branch, may be thrown away, and ends with a Finding: what was tested, on what, the result, and what it means for the decision it informs. Time boxes are estimates. When a box runs out, record what is known and decide together whether to continue.

### S1 Memory (first)

- **Question:** can each founder's laptop run the full set of databases and Keycloak next to normal work?
- **Informs:** D17 (one PostgreSQL per service), ADR 0001, ADR 0003.
- **Why first:** if the answer is no, D17 is cheapest to revisit before service code exists.
- **Method:** start six PostgreSQL containers (user-log, nutrition, profile, meal-plan, activity, Keycloak) and Keycloak. Set the same explicit memory limits on both laptops, because a JVM without a limit may size itself to the machine. Measure per container when idle and during repeated logins, with `docker stats`.
- **Not covered:** the Python services and ai-brain do not exist yet. The Finding must say so and leave room for them.
- **Who:** the founder with 32 GB measures; the founder with 16 GB repeats a short run, because each founder runs the full stack on their own laptop.
- **Time box:** 3 hours.
- **Thresholds: not decided.** Starting point for discussion (Hypothesis): about 3 GB is comfortable and about 4 GB is acceptable on the 16 GB laptop. One observation on that laptop (2026-12-30): 4.4 GB available with everyday programs open, 9.2 GB after closing some. The founders set the limits after seeing the measurements.
- **If it does not fit:** first run only the services a task needs (Compose profiles). Revisit D17 only if that is not enough.

### S2 TLS inside the tunnel

- **Question:** can the Flutter app make an HTTPS call to the laptop over WireGuard on a real iPhone and a real Android phone, with our own certificate and without turning off certificate checks?
- **Informs:** M2, the TLS open point in the [architecture README](../architecture/README.md#open-points).
- **Success:** the call works on both phones, and the same app refuses a server with a different certificate.
- **Who:** iPhone, the founder with the Mac and iPhone; Android, the other founder. The Mac (8 GB) only builds the app; the stack stays on the laptop.
- **Needs:** Flutter on the machines used, WireGuard on both phones.
- **Time box:** 8 hours in total.

### S3 Claude sign-in in a container

- **Question:** does a headless Claude Agent SDK session work inside a container with the founder's own sign-in, and does it survive a restart?
- **Informs:** ADR 0004 (D27), M5.
- **Success:** the session answers before and after a container restart, and we know what an expired or missing sign-in looks like to the calling code.
- **Result (2026-12-30):** works with a token mounted as a secret, so no volume is needed ([Finding](../spikes/s3-claude-sign-in.md), D37). The other founder's run is pending.
- **Security:** the token lives in an ignored local file. It never enters the image, the repository or the logs.
- **Who:** the founder with the 16 GB laptop.
- **Time box:** 6 hours.

## 6. Order of work

One topic per pull request (D6):

1. S1 Memory
2. Workspace, `common` and quality gates (R1, R4, R8)
3. CI (R5)
4. `profile`, Compose, migrations and secrets (R2, R3, R6)
5. Backup and restore (R7)
6. S2 and S3, in parallel
7. Sandbox list (R9), once the commands actually used are known

## 7. Test plan

| Level | What |
|---|---|
| Unit | Settings validation: missing and invalid values, no secret in the error text. Health check logic |
| Integration | Readiness and migrations against real PostgreSQL (testcontainers) |
| Contract | Schemathesis on the `profile` OpenAPI document |
| End to end | On both laptops: fresh clone, setup, `docker compose up`, ready; stop the database, 503; start it, ready again; backup, wipe, restore |
| AI evaluation | Not applicable in M0 |

## 8. Decisions needed

| Decision | When | Who |
|---|---|---|
| Making the repository public (D28): a separate, explicit order | Done on 2026-12-30 (D36); R5 is no longer blocked | Both founders |
| Memory limits, and whether D17 stands | After S1 | Both founders |
| How the app trusts our certificate | After S2, as an ADR before M2 | Both founders |
| Narrower sandbox list | With R9 | Both founders |

## 9. Exit criteria

- [ ] R1 to R9 meet their acceptance criteria.
- [ ] The end-to-end check in §7 passes on both laptops.
- [ ] S1, S2 and S3 are recorded as Findings, with any decision they lead to.
- [ ] `docs/setup.md` covers the new tools and was followed by the founder who did not write it.
