# 15. Sequence: tick a planned meal and update the daily counter

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

Ticking the box on the left of a row in the Today tab records the planned meal as eaten. user-log is the only place that counts calories eaten, so ticks and chat logs cannot be counted twice. Unticking discards the entry.

```mermaid
---
title: Healthify tick a planned meal - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant GW as gateway
    participant MP as meal-plan
    participant LG as user-log
    participant PR as profile

    U->>APP: ticks the box on a planned meal
    APP->>GW: POST tick slot
    GW->>MP: REST tick slot
    MP->>LG: REST create confirmed log entry (origin plan, slot ref, grams, kcal)
    alt saved
        LG-->>MP: entry id, new day total
        MP->>MP: mark slot ticked, store entry ref
        MP-->>GW: ok, day total
        GW->>PR: REST daily target
        PR-->>GW: kcal per day
        GW-->>APP: eaten so far and remaining (computed by services)
    else user-log unavailable
        LG-->>MP: error
        MP-->>GW: error, slot stays planned
        GW-->>APP: show retry, tick is not kept
    end
    opt user unticks
        U->>APP: unticks the box
        APP->>GW: POST untick slot
        GW->>MP: REST untick slot
        MP->>LG: REST discard entry ref
        LG-->>MP: new day total
        MP-->>GW: slot planned again
        GW-->>APP: counter updates
    end
```
