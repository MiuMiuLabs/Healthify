# Healthify

AI-powered health and nutrition product built by two founders. Early stage: the product is not defined yet, and ideas are not requirements.

## Current state

- Foundation assignment, **Phase 2 of 5: product discovery**. No application code yet; do not build product features until the MVP roadmap is approved.
- Decisions and their status live in `docs/decision-log.md`. Read it first; it is the source of truth.
- Discovery work lives in `docs/discovery/`.
- The founders' original brief (`prompt.md`) and machine-specific notes (`local/`) are kept out of version control.

## Phases

1. Environment and repository audit: done (2026-12-09).
2. Product discovery and research: in progress.
3. Architecture, Roadmap A (fast MVP), Roadmap B (long-term vision), ADRs: needs founder approval.
4. Development environment and agent harness: after approval.
5. Verification and handover.

## Working rules

- The founders make product and architecture decisions. Label statements as Idea, Hypothesis, Finding, Recommendation, Proposed or Approved, and never turn an idea into a requirement without approval.
- Ask for approval before: product, architecture or stack decisions; MVP scope; system-level installs; global Claude Code or OS settings; external services, MCP servers or credentials; destructive actions; remote repository governance; deployments; anything costly.
- MVP first, one complete capability at a time. No fake implementations, no mocks presented as real integrations; never hide failing tests or suppress errors.
- Research findings need sources. Keep verified facts separate from assumptions.

## Language

- Conversation with the founders: Greek.
- Everything committed to the repository (code, docs, commit messages, pull requests): English (proposal P1 in the decision log).

## Git and GitHub

- Never add AI attribution: no `Co-authored-by: Claude` or `Co-authored-by: Anthropic` trailers, no "Generated with" lines, no AI identity as author. `attribution` in `.claude/settings.json` turns off Claude Code's defaults.
- Keep the configured human Git identity. Never change it, never commit or push without explicit approval, and never rewrite history.
- Use `gh` and git for GitHub, not a GitHub MCP server. Remote: `MiuMiuOrganization/Healthify` (private; organization on GitHub Free).
