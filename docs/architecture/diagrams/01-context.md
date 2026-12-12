# 1. Context

Status: **Proposed, for discussion** · Level: context · See [README](../README.md) for legend and assumptions.

Healthify as one box, with its user and the external systems it talks to.

```mermaid
---
title: Healthify system - Context (Proposed)
---
flowchart LR
    USER["Founder or tester<br/>Person<br/>Logs food, asks what to eat"]
    HFY["Healthify<br/>Mobile app + local backend on the founder's laptop<br/>AI nutrition assistant"]
    ANTH["Anthropic<br/>Claude models, reached through the Claude Code CLI<br/>LLM inference"]
    GPL["Google Places API (New)<br/>Venue search by location"]
    FOOD["Food data source<br/>TBD, research pending"]

    USER -->|"uses the app on the phone"| HFY
    HFY -->|"HTTPS: prompts and tool results"| ANTH
    HFY -->|"HTTPS: nearby search with API key"| GPL
    HFY -.->|"import or lookup, protocol TBD"| FOOD

    classDef service fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef external fill:#e5e7eb,stroke:#4b5563,color:#0f172a
    classDef tbd fill:#fef9c3,stroke:#a16207,stroke-dasharray:5 5,color:#0f172a
    class HFY service
    class USER,ANTH,GPL external
    class FOOD tbd
```
