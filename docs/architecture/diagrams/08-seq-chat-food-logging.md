# 8. Sequence: chat food logging

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The main flow of the first slice. The model proposes, services compute, and the user confirms. Nothing is stored as final until the confirmation, which reaches user-log through the gateway and not through the AI (README, assumptions 5 and 6).

```mermaid
---
title: Healthify chat food logging - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant GW as gateway
    participant BR as ai-brain (Claude Code CLI)
    participant AN as Anthropic
    participant TL as mcp-tools
    participant NU as nutrition
    participant LG as user-log

    U->>APP: types "two eggs and toast for breakfast"
    APP->>GW: POST chat message (REST over WireGuard)
    GW->>GW: verify access token (Keycloak JWKS)
    GW->>BR: chat request
    BR->>AN: prompt plus tool definitions (HTTPS)
    AN-->>BR: tool call: search_foods
    BR->>TL: MCP tools/call search_foods
    TL->>NU: REST food search
    NU-->>TL: candidates with per-portion nutrients
    TL-->>BR: result wrapped as untrusted data
    BR->>AN: tool result
    AN-->>BR: tool call: propose_meal_log
    BR->>TL: MCP tools/call propose_meal_log
    TL->>LG: REST create entry with status pending
    LG-->>TL: pending entry id and computed totals
    TL-->>BR: pending entry, nothing confirmed yet
    BR->>AN: tool result
    AN-->>BR: final text
    BR-->>GW: SSE events: text and confirm card
    GW-->>APP: SSE events
    Note over APP: numbers on the card come from services, not from model text
    alt user confirms
        U->>APP: tap confirm
        APP->>GW: POST confirm entry id
        GW->>LG: REST confirm pending entry
        LG-->>GW: saved, new day total
        GW-->>APP: updated totals
    else user edits or rejects
        APP->>GW: POST correct or discard entry id
        GW->>LG: REST update or discard pending entry
        LG-->>GW: ok
        GW-->>APP: ok
    end
```
