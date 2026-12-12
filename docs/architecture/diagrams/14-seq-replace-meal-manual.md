# 14. Sequence: replace a planned meal manually

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The "Today" tab lists the planned meals. Each row has a tick box on the left ([15](15-seq-tick-meal.md)) and a pencil on the right. The pencil opens food search: the user finds, for example, "apple", picks one of the varieties in the database, enters pieces or grams, sees the computed nutrients, and saves. The meal goes into the meal history. No AI is involved. This is built first; the assistant ([13](13-seq-substitution-chat.md)) reuses the same endpoints afterwards.

```mermaid
---
title: Healthify replace a planned meal manually - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant GW as gateway
    participant MP as meal-plan
    participant NU as nutrition
    participant LG as user-log

    U->>APP: opens the Today tab
    APP->>GW: GET today's plan
    GW->>MP: REST today's slots
    MP-->>GW: slots with grams and kcal
    GW-->>APP: rows with a tick box and a pencil
    U->>APP: taps the pencil on a row
    U->>APP: types "apple"
    APP->>GW: GET food search
    GW->>NU: REST food search
    NU-->>GW: varieties with portions (piece sizes) and nutrients per 100 g
    GW-->>APP: results
    alt food found
        U->>APP: picks a variety, enters 2 pieces or 250 g
        APP->>GW: POST preview nutrients
        GW->>NU: REST compute nutrients for the amount
        NU-->>GW: kcal and macros
        GW-->>APP: preview
        U->>APP: taps save
        APP->>GW: POST replace slot with food and amount
        GW->>MP: REST replace slot
        MP->>LG: REST create confirmed log entry (origin plan, slot ref)
        LG-->>MP: entry id and new day total
        MP->>MP: mark slot replaced, store entry ref
        MP-->>GW: updated slot and day total
        GW-->>APP: row shows the new food, counter updates
    else nothing matches
        GW-->>APP: empty result
        APP-->>U: "no match" (adding a custom food is TBD)
    end
```
