# 16. Sequence: step sync

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The phone's own step data (HealthKit on iOS, Health Connect on Android) is read by the app and sent to activity. When sync runs (on app open, in the background, or both) is TBD.

```mermaid
---
title: Healthify step sync - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant OS as HealthKit or Health Connect
    participant GW as gateway
    participant AC as activity

    U->>APP: opens the app (sync trigger TBD)
    APP->>OS: request step permission, first time only
    alt permission granted
        OS-->>APP: steps per day since last sync
        APP->>GW: POST step days (REST over WireGuard)
        GW->>AC: REST upsert step days
        AC-->>GW: today's steps and goal
        GW-->>APP: progress against the daily goal
    else permission denied
        OS-->>APP: denied
        APP-->>U: steps hidden, explain how to enable
    end
    opt user changes the goal
        U->>APP: sets 8000 steps per day
        APP->>GW: PUT step goal
        GW->>AC: REST save goal
        AC-->>GW: ok
    end
```
