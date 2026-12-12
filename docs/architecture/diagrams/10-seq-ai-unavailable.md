# 10. Sequence: AI unavailable, degraded mode

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The Claude sign-in has an end date, so the AI can become unavailable. The app must keep working without it: manual food search and manual logging go straight through the gateway to nutrition and user-log. This is why the gateway reaches nutrition and places directly, next to the MCP path.

```mermaid
---
title: Healthify AI unavailable, degraded mode - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    actor F as Founder
    participant APP as Phone app
    participant GW as gateway
    participant BR as ai-brain
    participant NU as nutrition
    participant LG as user-log

    APP->>GW: GET status
    GW->>BR: health check
    BR-->>GW: sign-in expired
    GW-->>APP: AI unavailable, reason: sign-in expired
    Note over APP: chat disabled, banner shows AI assistant offline
    U->>APP: searches a food manually
    APP->>GW: GET food search
    GW->>NU: REST food search
    NU-->>GW: results
    GW-->>APP: results
    U->>APP: saves an entry manually
    APP->>GW: POST entry
    GW->>LG: REST create confirmed entry
    LG-->>GW: saved, new day total
    GW-->>APP: updated totals
    F->>BR: sign in again inside the container
    GW->>BR: health check
    BR-->>GW: ok
    GW-->>APP: AI available
```
