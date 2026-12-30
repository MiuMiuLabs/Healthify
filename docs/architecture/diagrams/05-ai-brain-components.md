# 5. Inside ai-brain

Status: **Proposed, for discussion** · Level: component · See [README](../README.md) for legend and assumptions.

The brain is behind a port, so the first adapter (Claude Code) can later sit next to a local model or another commercial LLM without changing the rest of the system.

```mermaid
---
title: Healthify ai-brain - Component (Proposed)
---
flowchart LR
    GW["gateway<br/>caller"]
    subgraph BRAIN["ai-brain container"]
        API["Chat API<br/>REST + SSE<br/>receives messages, streams events back"]
        SESS["Session manager<br/>conversation state per user"]
        POL["Prompt and policy<br/>system prompt, tool allowlist"]
        PORT["Brain port<br/>interface: send message, stream events, cancel"]
        CC["Claude Code adapter<br/>starts the CLI headless<br/>built-in tools off, strict MCP config, no permission prompts"]
        MCPCFG["MCP config builder<br/>URL and token of mcp-tools"]
        EVT["Event translator<br/>CLI output to app events:<br/>text, tool progress, confirm card"]
        HEALTH["Login health check<br/>detects expired sign-in, reports AI unavailable"]
        ALT["Other adapters<br/>local model or other LLM, later"]
    end
    TOOLS["mcp-tools"]
    VOL[("Claude token<br/>Compose secret")]
    ANTH["Anthropic"]

    GW -->|"chat request"| API
    API --> SESS
    SESS --> POL
    SESS --> PORT
    PORT --> CC
    PORT -.-> ALT
    MCPCFG --> CC
    CC -->|"CLI output stream"| EVT
    EVT -->|"events"| API
    API -->|"SSE"| GW
    HEALTH -->|"status ok or sign-in expired"| API
    HEALTH -.->|"checks token exists"| VOL
    CC -->|"MCP over HTTP"| TOOLS
    CC -->|"HTTPS"| ANTH
    VOL -.->|"mount"| CC

    classDef service fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef tool fill:#ede9fe,stroke:#6d28d9,color:#0f172a
    classDef data fill:#dcfce7,stroke:#15803d,color:#0f172a
    classDef external fill:#e5e7eb,stroke:#4b5563,color:#0f172a
    classDef tbd fill:#fef9c3,stroke:#a16207,stroke-dasharray:5 5,color:#0f172a
    class API,SESS,POL,PORT,CC,MCPCFG,EVT,HEALTH service
    class TOOLS tool
    class VOL data
    class GW,ANTH external
    class ALT tbd
```
