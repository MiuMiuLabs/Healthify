# 6. Inside mcp-tools

Status: **Proposed, for discussion** · Level: component · See [README](../README.md) for legend and assumptions.

One MCP container with one module per domain. Tool names are illustrative examples, not decisions. The tool list belongs to Phase 3.

```mermaid
---
title: Healthify mcp-tools - Component (Proposed)
---
flowchart LR
    BRAIN["ai-brain<br/>MCP client"]
    subgraph TOOLS["mcp-tools container"]
        SRV["MCP server<br/>Streamable HTTP"]
        AUTH["Token check<br/>accepts only tokens issued for mcp-tools"]
        REG["Tool registry<br/>workflow-shaped tools, each marked read or write"]
        subgraph MODS["One module per domain"]
            MNUT["nutrition module<br/>examples: search_foods, find_recipes_with (RAG)"]
            MPLA["places module<br/>example: find_nearby_places (restaurants or shops)"]
            MLOG["user-log module<br/>examples: get_day_summary, propose_meal_log"]
            MPRO["profile module<br/>example: get_calorie_budget"]
            MMPL["meal-plan module<br/>examples: get_today_plan, propose_meal_substitution"]
        end
        GATE["Write gate<br/>write tools only create pending entries, user confirms in the app"]
        WRAP["Untrusted-content wrapper<br/>marks venue text and food names as data"]
        CLI["Service clients<br/>REST, own credential per service, timeouts"]
        AUD["Audit log<br/>tool name, outcome, duration"]
    end
    NUT["nutrition"]
    PLA["places"]
    LOG["user-log"]
    PRO["profile"]
    MPL["meal-plan"]

    BRAIN -->|"MCP over HTTP, bearer token"| SRV
    SRV --> AUTH
    AUTH --> REG
    REG --> MNUT
    REG --> MPLA
    REG --> MLOG
    REG --> MPRO
    REG --> MMPL
    MMPL --> GATE
    MPRO --> CLI
    MLOG --> GATE
    MNUT --> CLI
    MPLA --> CLI
    GATE --> CLI
    CLI -->|"REST"| NUT
    CLI -->|"REST"| PLA
    CLI -->|"REST"| LOG
    CLI -->|"REST"| PRO
    CLI -->|"REST"| MPL
    CLI --> WRAP
    WRAP -->|"result"| SRV
    REG --> AUD

    classDef service fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef tool fill:#ede9fe,stroke:#6d28d9,color:#0f172a
    classDef external fill:#e5e7eb,stroke:#4b5563,color:#0f172a
    class SRV,AUTH,REG,MNUT,MPLA,MLOG,MPRO,MMPL,GATE,WRAP,CLI,AUD tool
    class NUT,PLA,LOG,PRO,MPL service
    class BRAIN external
```
