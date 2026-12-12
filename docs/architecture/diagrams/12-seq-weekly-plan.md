# 12. Sequence: onboarding and weekly plan generation

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The user enters body data and a goal, profile computes BMI and a calorie target, and meal-plan builds a week of meals that fits the target. Numbers come from services, not from model text. The BMR formula and the plan-building method (rules, solver or AI) are TBD.

```mermaid
---
title: Healthify onboarding and weekly plan - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant GW as gateway
    participant PR as profile
    participant MP as meal-plan
    participant NU as nutrition

    U->>APP: enters height, weight, age, sex, activity level, goal, preferences
    APP->>GW: POST profile (REST over WireGuard)
    GW->>PR: REST save profile
    PR->>PR: compute BMI and kcal per day (formula TBD)
    PR-->>GW: BMI and daily calorie target
    GW-->>APP: show target, user accepts
    U->>APP: taps "create my week"
    APP->>GW: POST generate plan
    GW->>MP: REST generate plan for week
    MP->>PR: REST get target and preferences
    PR-->>MP: kcal per day, preferences
    MP->>NU: REST candidate recipes matching preferences
    NU-->>MP: recipes with kcal per serving
    MP->>MP: assign recipes and grams to each day and meal (method TBD)
    alt plan fits the target
        MP-->>GW: plan with slots, grams and kcal per slot
        GW-->>APP: plan
        APP-->>U: week view or today view
    else not enough recipes match
        MP-->>GW: error with reason
        GW-->>APP: ask the user to relax preferences
    end
```
