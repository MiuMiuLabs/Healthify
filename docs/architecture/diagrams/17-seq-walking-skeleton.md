# 17. Sequence: walking skeleton (feature 1, onboarding)

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The first end-to-end slice (D19, feature 1): one real path from the Flutter app through gateway and profile to PostgreSQL. No AI, no login yet: under D11 the stack runs locally for the founders, and Keycloak is added before feature 2. The emulator or phone reaches the laptop directly on the local machine until the WireGuard step lands. The BMR formula (for example Mifflin-St Jeor) is to be confirmed with a source.

```mermaid
---
title: Healthify walking skeleton, onboarding - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Flutter app
    participant GW as gateway (FastAPI)
    participant PR as profile (FastAPI)
    participant PDB as profile database (PostgreSQL)

    U->>APP: enters height, weight, age, sex, activity level, goal
    APP->>APP: client-side checks (required fields, ranges)
    APP->>GW: POST /profile (REST, generated Dart client)
    GW->>PR: POST /profile
    PR->>PR: Pydantic validation
    alt input valid
        PR->>PR: compute BMI and daily kcal target (formula TBD)
        PR->>PDB: insert or update profile (SQLAlchemy, one transaction)
        PDB-->>PR: committed
        PR-->>GW: 200 profile with BMI and kcal target
        GW-->>APP: 200
        APP-->>U: shows BMI and daily target
    else input invalid
        PR-->>GW: 422 with field errors
        GW-->>APP: 422
        APP-->>U: highlights the wrong fields
    else database unavailable
        PR-->>GW: 503
        GW-->>APP: 503
        APP-->>U: "could not save, try again"
    end
    Note over APP,PDB: Done when the target survives a stack restart and unit, integration (testcontainers) and widget tests pass in CI
```
