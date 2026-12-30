# ADR 0004: Run the AI as a headless Claude Agent SDK session on the founders' own sign-in

Status: Approved (records D11, D21 and D27 in [`../decision-log.md`](../decision-log.md))
Date: 2026-12-17

## Context and problem statement

The assistant (ai-brain) reaches every flow through chat and calls tools in mcp-tools (ADR 0001). The product runs locally for the two founders only, with no outside users (D11, D25), and the budget for LLM APIs and hosting is 0 EUR (D21). We need model access that costs nothing extra at this stage and can be swapped for a production setup later.

## Decision drivers

- Zero extra cost (D21); the founders already pay for Claude subscriptions.
- Only the founders use the product (D11, D25).
- A clean switch to an API key if the product goes to production (D11).
- An MCP server cannot call an LLM; an LLM session calls MCP tools ([`round2-discussion-mobile-ai.md`](../discovery/round2-discussion-mobile-ai.md) §3, Finding).

## Considered options

1. Metered Claude API key (Claude Developer Platform): the standard path for an application, but it costs money, which D21 rules out for now.
2. A local open-weights model: no cost, but weaker tool use and heavy on a laptop already running the full stack (listed for completeness, not discussed by the founders).
3. A headless Claude Agent SDK session in ai-brain, authenticated with the founder's own Claude Code sign-in (chosen, D27).

## Decision outcome

Option 3. ai-brain runs a headless Claude Agent SDK session authenticated with the founder's own Claude Code sign-in, on that founder's laptop, and calls tools through mcp-tools. Each founder runs their own stack ([`../architecture/README.md`](../architecture/README.md), assumption 8). If the product moves to production, ai-brain uses an API key instead; that move is a separate decision (D11, D21).

## Consequences

Good:

- No extra cost; real model quality for the demo.
- The model provider stays behind ai-brain, so the switch to an API key changes one service.

Bad:

- Terms-of-service risk: a personal subscription is meant for direct use by the subscriber, not for running a service. Accepted for the local two-person stage only (D21; round2-discussion §3).
- The sign-in expires; the app needs a degraded mode while the AI is unavailable (diagram 10). Manual flows keep working because they call services directly.
- The subscription's usage limits apply to the product too.

Risks:

- The sign-in works inside a container, also after a restart (spike S3, [`../spikes/s3-claude-sign-in.md`](../spikes/s3-claude-sign-in.md)). A token that really expired is not tested yet.
- One shared account is ruled out: Anthropic's consumer terms do not allow it. Each founder uses their own token (D37).
- The spike used `claude-agent-sdk` 0.2.205. The version is checked again when ai-brain is built (D20).

## Confirmation

- Spike: ai-brain in its container completes one tool call through mcp-tools with the founder's sign-in.
- With the sign-in removed or expired, chat shows the degraded mode and every manual flow still works.

## Sources

- [`../decision-log.md`](../decision-log.md): D11, D20, D21, D25, D27; open questions
- [`../discovery/round2-discussion-mobile-ai.md`](../discovery/round2-discussion-mobile-ai.md) §3 (terms-of-service finding, MCP finding)
- [`../architecture/README.md`](../architecture/README.md): assumption 8, open points; diagram 10
