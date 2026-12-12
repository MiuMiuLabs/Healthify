# 4. Credentials and trust boundaries

Status: **Proposed, for discussion** · Level: container · See [README](../README.md) for legend and assumptions.

Which credential protects which hop, and where each secret is stored. Only names and locations appear here, never values. How secrets are stored is undecided.

```mermaid
---
title: Healthify credentials and trust boundaries - Container (Proposed)
---
flowchart LR
    subgraph Z0["Zone 0: phone"]
        APP["Mobile app<br/>holds device credential and WireGuard peer key"]
    end

    subgraph Z1["Zone 1: authenticated edge"]
        GW["gateway<br/>checks device credential on every request"]
    end

    subgraph Z2["Zone 2: AI zone (model output is untrusted)"]
        BRAIN["ai-brain<br/>runs Claude Code with built-in tools off"]
        TOOLS["mcp-tools<br/>validates its own token, wraps untrusted content,<br/>write tools only create pending entries"]
    end

    subgraph Z3["Zone 3: domain services"]
        NUT["nutrition"]
        PLA["places"]
        LOG["user-log"]
        PRO["profile"]
        MPL["meal-plan"]
        ACT["activity"]
    end

    subgraph Z4["Zone 4: external"]
        ANTH["Anthropic"]
        GPL["Google Places API (New)"]
    end

    subgraph SECRETS["Secret storage (mechanism TBD, no values in the repo)"]
        S1[("WireGuard keys<br/>host config")]
        S2[("claude-config volume<br/>Claude login")]
        S3[("MCP token for mcp-tools")]
        S4[("Per-service credentials<br/>tools and meal-plan to each domain service")]
        S5[("Google Places API key")]
        S6[("Pairing token<br/>single use, short expiry")]
    end

    APP ==>|"WireGuard peer key, then device credential"| GW
    GW -->|"internal network, gateway-to-service credential (TBD)"| BRAIN
    BRAIN -->|"bearer token issued for mcp-tools only"| TOOLS
    TOOLS -->|"own credential per service, no token passthrough"| NUT
    TOOLS -->|"own credential per service"| PLA
    TOOLS -->|"own credential per service"| LOG
    GW -->|"gateway credential"| LOG
    GW -->|"gateway credential"| PRO
    GW -->|"gateway credential"| MPL
    GW -->|"gateway credential"| ACT
    TOOLS -->|"own credential per service"| PRO
    TOOLS -->|"own credential per service"| MPL
    MPL -->|"own credential per service"| NUT
    MPL -->|"own credential per service"| LOG
    BRAIN -->|"Claude login from volume"| ANTH
    PLA -->|"API key"| GPL

    S1 -.-> APP
    S6 -.-> APP
    S2 -.-> BRAIN
    S3 -.-> BRAIN
    S3 -.-> TOOLS
    S4 -.-> TOOLS
    S4 -.-> MPL
    S5 -.-> PLA

    classDef service fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef tool fill:#ede9fe,stroke:#6d28d9,color:#0f172a
    classDef data fill:#dcfce7,stroke:#15803d,color:#0f172a
    classDef external fill:#e5e7eb,stroke:#4b5563,color:#0f172a
    classDef tbd fill:#fef9c3,stroke:#a16207,stroke-dasharray:5 5,color:#0f172a
    class APP,GW,BRAIN,NUT,PLA,LOG,PRO,MPL,ACT service
    class TOOLS tool
    class ANTH,GPL external
    class S1,S2,S3,S4,S5,S6 tbd
```
