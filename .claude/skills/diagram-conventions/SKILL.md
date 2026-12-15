---
name: diagram-conventions
description: Conventions for Healthify architecture diagrams in Mermaid (container view, sequence diagrams, legends, TBD markers). Use whenever a diagram of the system, a flow or a data model is drafted or revised.
---
# Diagram conventions

Diagrams are text (Mermaid) so they live in Markdown and can be reviewed in pull requests. Show the draft in chat first, as a code block. Do not write files unless the founders order it.

## Levels (C4 vocabulary)
- Context: the product, its users and external systems.
- Container: deployable units (app, gateway, services, databases) and the protocols between them. This is the default level.
- Component: the inside of one container, only when needed.
One diagram per level. Never mix levels in one picture.

## Mermaid rules
- `flowchart LR` for container views, `sequenceDiagram` for a flow over time (one scenario per diagram, include the failure path that matters), `erDiagram` for data models.
- Title in YAML front matter: `title: Healthify <what> - <level> (Proposed)`. The status in the title matches the decision log.
- Node text: name on the first line, then `<br/>`, then technology and one responsibility. Quote every label.
- Edge labels: protocol and purpose (`REST`, `MCP over HTTP`, `SSE`, `HTTPS`). Show trust boundaries with subgraphs (phone, laptop, Docker network, external).
- Styles with `classDef`: service (blue), tool layer (purple), data (green), external (grey), undecided (dashed outline, yellow fill). Anything not decided is marked TBD. Never draw an undecided choice as if it were decided.
- Dashed edge: optional or later. Thick edge: crosses the network boundary from the phone.
- No secrets, tokens, IP addresses or real personal data in diagrams. English only.

## After drawing
1. List the design choices you assumed that the founders did not state.
2. Say that the syntax was checked by eye only, unless it was rendered, and suggest rendering it at mermaid.live or in the VS Code preview.
3. Keep node IDs stable between revisions so diffs stay readable.
