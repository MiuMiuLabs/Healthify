# Healthify

AI-powered health and nutrition product built by two founders. Early stage: the product is not defined yet, and ideas are not requirements.

## Current state

- Foundation assignment, **Phase 2 of 5: product discovery**. No application code yet; do not build product features until the MVP roadmap is approved.
- Decisions and their status live in `docs/decision-log.md`. Read it first; it is the source of truth.
- Discovery work lives in `docs/discovery/`.
- Machine setup for a founder: `docs/setup.md`.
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

### Branches and pull requests (D6)

- Never commit or push to `main`. Every change goes on a short-lived branch from an up-to-date `main` and reaches `main` through a pull request that the other founder reviews.
- Branch names: `<type>/<short-kebab-description>`, for example `docs/round-2-decisions`. Types: `feat`, `fix`, `docs`, `chore`, `ci`, `refactor`, `test`, `spike` (time-boxed experiment, may be thrown away).
- One topic per branch and per pull request. Merge with squash, then delete the branch. Tag releases on `main` (`v0.1.0` for the demo).
- Start work with `git switch main && git pull --ff-only`, then `git switch -c <branch>`. Never force-push a shared branch.
- Enforcement on GitHub Free is by convention: the `.githooks/pre-push` hook (enabled per clone with `git config core.hooksPath .githooks`) and deny rules in `.claude/settings.json`.

### Shared Claude Code setup (D7)

- `.claude/settings.json` and `.claude/hooks/guard.py` are shared through Git: sandbox, permission rules, credential protection and the guard hook. Changes to them go through a pull request like any other change. Personal settings belong in `.claude/settings.local.json` (ignored) or the user's `~/.claude/settings.json`.
- Sandbox: `gh`, `git ls-remote/fetch/pull/push/clone`, `docker`, `npm` and `uv` run outside the sandbox only when the command stands alone. In a compound command (`a && b`, pipes, `cd`, redirects, heredocs) they run sandboxed and fail on network access.
