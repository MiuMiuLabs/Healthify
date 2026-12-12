# 13. Sequence: ingredient substitution through chat

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

The user tells the assistant an ingredient is missing. The assistant asks what is at home, searches recipes with RAG, and falls back to nearby shops or restaurants that fit the remaining calorie budget. Built after the manual flow ([14](14-seq-replace-meal-manual.md)), on top of the same service endpoints. Nothing in the plan changes until the user confirms.

```mermaid
---
title: Healthify ingredient substitution through chat - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant GW as gateway
    participant BR as ai-brain (Claude Code CLI)
    participant AN as Anthropic
    participant TL as mcp-tools
    participant MP as meal-plan
    participant NU as nutrition
    participant PR as profile
    participant LG as user-log
    participant PL as places

    U->>APP: "I have no beef for today's dinner"
    APP->>GW: POST chat message
    GW->>BR: chat request
    BR->>AN: prompt plus tool definitions
    AN-->>BR: tool call: get_today_plan
    BR->>TL: MCP get_today_plan
    TL->>MP: REST today's slots
    MP-->>TL: slots
    TL-->>BR: slots
    BR-->>APP: SSE "what do you have at home?"
    U->>APP: "chicken, rice, peppers"
    APP->>GW: POST chat message
    GW->>BR: chat request
    BR->>AN: prompt with history
    AN-->>BR: tool call: find_recipes_with
    BR->>TL: MCP find_recipes_with (ingredients on hand, slot kcal)
    TL->>MP: REST save pantry items
    TL->>NU: REST RAG search over recipes
    NU-->>TL: matching recipes with kcal
    alt a recipe fits
        TL-->>BR: recipes wrapped as untrusted data
        BR->>AN: tool result
        AN-->>BR: tool call: propose_meal_substitution
        BR->>TL: MCP propose_meal_substitution
        TL->>MP: REST create pending replacement for the slot
        MP-->>TL: pending replacement with computed kcal
        TL-->>BR: pending, nothing changed yet
        BR-->>APP: SSE text and confirm card
        U->>APP: tap confirm
        APP->>GW: POST confirm replacement
        GW->>MP: REST apply replacement to the slot
        MP-->>GW: updated slot
    else nothing at home fits
        TL-->>BR: no match
        BR->>AN: tool result
        AN-->>BR: tool call: get_calorie_budget
        BR->>TL: MCP get_calorie_budget
        TL->>PR: REST daily target
        TL->>LG: REST today's confirmed total
        TL-->>BR: remaining kcal (computed by services)
        AN-->>BR: tool call: find_nearby_places (restaurants or shops)
        BR->>TL: MCP find_nearby_places
        TL->>PL: REST nearby search
        PL-->>TL: venues
        TL-->>BR: venues and remaining kcal, as untrusted data
        BR-->>APP: SSE suggestions that fit the remaining budget
    end
```
