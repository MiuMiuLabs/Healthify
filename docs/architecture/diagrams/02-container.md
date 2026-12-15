# 2. Container view

Status: **Proposed, for discussion** · Level: container · See [README](../README.md) for legend and assumptions.

Deployable units and the protocols between them, for the full D13 scope (microservices, D15). Every service we build is Python with FastAPI, and every database is PostgreSQL (D17). Keycloak is an off-the-shelf identity provider; it is drawn grey because we run it but do not build it. Each founder's laptop runs the full stack, and the founder's phone connects to it through a WireGuard tunnel.

```mermaid
---
title: Healthify system - Container (Proposed)
---
flowchart LR
    subgraph PHONE["Founder's phone (iOS or Android)"]
        APP["Mobile app<br/>Flutter / Dart<br/>English UI: chat, today's plan, food log, nearby, steps<br/>reads steps from HealthKit or Health Connect"]
    end

    subgraph LAPTOP["Same founder's laptop"]
        WG["WireGuard endpoint<br/>host or container: TBD<br/>one peer per paired device"]
        subgraph STACK["Docker stack: every service containerised"]
            GW["gateway<br/>Python / FastAPI<br/>JWT check, routing, SSE relay"]
            BRAIN["ai-brain<br/>Python / FastAPI<br/>brain port + Claude Code adapter"]
            TOOLS["mcp-tools<br/>MCP server, Python<br/>workflow-shaped tools, one container"]
            NUT["nutrition<br/>Python / FastAPI<br/>food search, nutrient maths, RAG retrieval"]
            PLA["places<br/>Python / FastAPI<br/>venue search facade"]
            LOG["user-log<br/>Python / FastAPI<br/>food log, chat history, pending entries"]
            PRO["profile<br/>Python / FastAPI<br/>onboarding, BMI, calorie target"]
            MPL["meal-plan<br/>Python / FastAPI<br/>weekly plan, check-off, substitution"]
            ACT["activity<br/>Python / FastAPI<br/>daily steps, step goal"]
            DB[("user-log database<br/>PostgreSQL")]
            PDB[("profile database<br/>PostgreSQL")]
            MDB[("meal-plan database<br/>PostgreSQL")]
            ADB[("activity database<br/>PostgreSQL")]
            IDP["identity provider<br/>Keycloak<br/>OIDC login, issues access and refresh tokens"]
            KDB[("Keycloak database<br/>PostgreSQL")]
            NDB[("nutrition store<br/>foods, recipes, pgvector for RAG<br/>PostgreSQL")]
        end
        CREDS[("claude-config<br/>named volume<br/>Claude login done inside the container")]
    end

    subgraph EXT["External services"]
        ANTH["Anthropic<br/>Claude models"]
        GPL["Google Places API (New)"]
        FOOD["Food data source<br/>TBD"]
        REC["Recipe source<br/>TBD"]
    end

    APP ==>|"WireGuard tunnel: REST + SSE"| WG
    WG -->|"tunnel traffic to the gateway address"| GW
    WG -->|"tunnel traffic to the identity provider: OIDC Authorization Code + PKCE"| IDP
    GW -->|"HTTPS: signing keys (JWKS)"| IDP
    IDP --> KDB
    GW -->|"chat requests, SSE events, confirm cards"| BRAIN
    GW -->|"REST: log, history, confirm"| LOG
    GW -->|"REST: food search, manual correction"| NUT
    GW -->|"REST: nearby search (restaurants or shops)"| PLA
    GW -->|"REST: onboarding, targets"| PRO
    GW -->|"REST: plan view, tick, replace"| MPL
    GW -->|"REST: step sync"| ACT
    BRAIN -->|"MCP over HTTP, own token"| TOOLS
    TOOLS -->|"REST, service credential"| NUT
    TOOLS -->|"REST, service credential"| PLA
    TOOLS -->|"REST, service credential"| LOG
    TOOLS -->|"REST, service credential"| PRO
    TOOLS -->|"REST, service credential"| MPL
    MPL -->|"REST: recipes, RAG search"| NUT
    MPL -->|"REST: target"| PRO
    MPL -->|"REST: write log entry on tick"| LOG
    PRO --> PDB
    MPL --> MDB
    ACT --> ADB
    LOG --> DB
    NUT --> NDB
    CREDS -.->|"mounted at the Claude config path"| BRAIN
    BRAIN -->|"HTTPS through Claude Code CLI"| ANTH
    PLA -->|"HTTPS with API key"| GPL
    NUT -.->|"import or lookup, TBD"| FOOD
    NUT -.->|"import, TBD"| REC

    classDef service fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef tool fill:#ede9fe,stroke:#6d28d9,color:#0f172a
    classDef data fill:#dcfce7,stroke:#15803d,color:#0f172a
    classDef external fill:#e5e7eb,stroke:#4b5563,color:#0f172a
    classDef tbd fill:#fef9c3,stroke:#a16207,stroke-dasharray:5 5,color:#0f172a
    class APP,GW,BRAIN,NUT,PLA,LOG,PRO,MPL,ACT service
    class IDP external
    class TOOLS tool
    class DB,NDB,CREDS,PDB,MDB,ADB,KDB data
    class ANTH,GPL external
    class WG,FOOD,REC tbd
```
