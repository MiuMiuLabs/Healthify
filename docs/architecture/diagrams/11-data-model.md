# 11. Logical data model

Status: **Proposed, for discussion** · Level: data · See [README](../README.md) for legend and assumptions.

A logical model, not a schema. Each owning service stores its part in its own PostgreSQL (D17). Dashed relationships are soft references across services, with no database-level foreign key. It covers the full D13 scope.

> **Not yet revised for Keycloak (D20).** `USER_ACCOUNT` and `DEVICE` below date from the earlier device-credential design. User accounts now live in Keycloak and the user id is the one the gateway forwards from the verified token; WireGuard peers are not stored by the gateway. See the open point in the [README](../README.md#open-points).

**Ownership (assumed, one database per service, D15):**

| Service | Owns |
|---|---|
| user-log | `USER_ACCOUNT`, `DEVICE`, `FOOD_LOG_ENTRY`, `CHAT_SESSION`, `CHAT_MESSAGE`, `TOOL_CALL_AUDIT` |
| nutrition | `FOOD_ITEM`, `FOOD_PORTION`, `RECIPE`, `RECIPE_INGREDIENT` (and the vector index used for RAG) |
| profile | `USER_PROFILE`, `CALORIE_TARGET` |
| meal-plan | `MEAL_PLAN`, `PLAN_MEAL_SLOT`, `PANTRY_ITEM` |
| activity | `STEP_DAY`, `STEP_GOAL` |
| places | nothing (no Google Places content is stored) |

`FOOD_LOG_ENTRY` in user-log is the only record of calories eaten. Ticking or replacing a planned meal writes a log entry there; the daily counter is the sum of confirmed entries.

```mermaid
---
title: Healthify logical data model - Data (Proposed)
---
erDiagram
    USER_ACCOUNT ||--o{ DEVICE : "pairs"
    USER_ACCOUNT ||..o| USER_PROFILE : "soft reference across services"
    USER_ACCOUNT ||--o{ FOOD_LOG_ENTRY : "logs"
    USER_ACCOUNT ||--o{ CHAT_SESSION : "opens"
    CHAT_SESSION ||--o{ CHAT_MESSAGE : "contains"
    CHAT_MESSAGE ||--o{ TOOL_CALL_AUDIT : "triggers"
    CHAT_MESSAGE |o--o{ FOOD_LOG_ENTRY : "proposes"
    FOOD_ITEM ||--o{ FOOD_PORTION : "has"
    FOOD_ITEM ||..o{ FOOD_LOG_ENTRY : "soft reference across services"
    FOOD_PORTION |o..o{ FOOD_LOG_ENTRY : "soft reference across services"
    USER_PROFILE ||--o{ CALORIE_TARGET : "computes"
    USER_ACCOUNT ||..o{ MEAL_PLAN : "soft reference across services"
    MEAL_PLAN ||--|{ PLAN_MEAL_SLOT : "contains"
    RECIPE ||..o{ PLAN_MEAL_SLOT : "soft reference across services"
    RECIPE ||--|{ RECIPE_INGREDIENT : "uses"
    FOOD_ITEM ||--o{ RECIPE_INGREDIENT : "is"
    PLAN_MEAL_SLOT |o..o| FOOD_LOG_ENTRY : "soft reference across services"
    USER_ACCOUNT ||..o{ PANTRY_ITEM : "soft reference across services"
    USER_ACCOUNT ||..o{ STEP_DAY : "soft reference across services"
    USER_ACCOUNT ||..o| STEP_GOAL : "soft reference across services"

    USER_ACCOUNT {
        uuid id PK
        string display_name
        datetime created_at
    }
    DEVICE {
        uuid id PK
        uuid user_id FK
        string label
        datetime paired_at
        datetime last_seen_at
        datetime revoked_at
    }
    USER_PROFILE {
        uuid user_id PK
        int height_cm
        float weight_kg
        int age_years
        string sex
        string activity_level
        string goal "lose weight, keep, or gain mass"
        string food_preferences
    }
    CALORIE_TARGET {
        uuid id PK
        uuid user_id FK
        float bmi "computed by profile"
        int kcal_per_day "computed by profile, formula TBD"
        date valid_from
    }
    MEAL_PLAN {
        uuid id PK
        uuid user_id "soft reference"
        date week_start
        int kcal_target_snapshot
        string status "draft or active"
    }
    PLAN_MEAL_SLOT {
        uuid id PK
        uuid plan_id FK
        date day
        string meal "breakfast, lunch, dinner or snack"
        string recipe_ref "id in nutrition store"
        float grams
        float kcal "computed by a service"
        string state "planned, ticked or replaced"
        uuid log_entry_ref "id in user-log, nullable"
    }
    PANTRY_ITEM {
        uuid id PK
        uuid user_id "soft reference"
        string food_ref "id in nutrition store"
        datetime reported_at
    }
    RECIPE {
        string id PK
        string source "TBD recipe source"
        string name
        float kcal_per_serving
    }
    RECIPE_INGREDIENT {
        string recipe_id PK, FK
        string food_item_id PK, FK
        float grams
    }
    STEP_DAY {
        uuid id PK
        uuid user_id "soft reference"
        date day
        int steps
        string source "HealthKit or Health Connect"
        datetime synced_at
    }
    STEP_GOAL {
        uuid user_id PK
        int steps_per_day
    }
    FOOD_ITEM {
        string id PK
        string source "TBD data source"
        string name
        string locale
        float kcal_per_100g
        float protein_g_per_100g
        float carbs_g_per_100g
        float fat_g_per_100g
    }
    FOOD_PORTION {
        string id PK
        string food_item_id FK
        string label
        float grams
    }
    FOOD_LOG_ENTRY {
        uuid id PK
        uuid user_id FK
        string food_ref "id in nutrition store"
        string food_name_snapshot
        float grams
        float kcal "computed by a service, snapshot"
        datetime eaten_at
        string status "pending, confirmed or discarded"
        string origin "chat, manual or plan"
        uuid plan_slot_ref "id in meal-plan, nullable"
        float portion_count "pieces, nullable"
        uuid chat_message_id FK "nullable"
    }
    CHAT_SESSION {
        uuid id PK
        uuid user_id FK
        datetime started_at
    }
    CHAT_MESSAGE {
        uuid id PK
        uuid session_id FK
        string role "user or assistant"
        string content
        datetime created_at
    }
    TOOL_CALL_AUDIT {
        uuid id PK
        uuid message_id FK
        string tool_name
        string outcome
        int duration_ms
        datetime called_at
    }
```
