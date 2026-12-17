# 9. Sequence: nearby venue search

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

Venue search through Google Places (D10). Feature 7 in the build order (D19). Location precision sent to Google is an open point (README).

```mermaid
---
title: Healthify nearby venue search - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Phone app
    participant GW as gateway
    participant BR as ai-brain (Claude Code CLI)
    participant AN as Anthropic
    participant TL as mcp-tools
    participant PL as places
    participant GP as Google Places API (New)

    U->>APP: asks "what can I eat nearby?"
    APP->>APP: ask for location permission, foreground only
    APP->>GW: chat message with location (precision TBD)
    GW->>BR: chat request
    BR->>AN: prompt plus tool definitions
    AN-->>BR: tool call: find_nearby_places
    BR->>TL: MCP tools/call find_nearby_places
    TL->>PL: REST nearby search
    PL->>GP: HTTPS nearby search with API key and field mask
    alt Google answers
        GP-->>PL: venues
        PL-->>TL: normalised venues
        TL-->>BR: venues wrapped as untrusted data
        BR->>AN: tool result
        AN-->>BR: suggestions text
        BR-->>GW: SSE events
        GW-->>APP: SSE events
    else error, quota or key problem
        GP-->>PL: error
        PL-->>TL: error
        TL-->>BR: tool error, places unavailable
        BR->>AN: tool error
        AN-->>BR: text saying venue search is unavailable
        BR-->>GW: SSE events
        GW-->>APP: SSE events
    end
```
