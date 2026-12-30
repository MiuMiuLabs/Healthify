# Healthify

AI-powered health and nutrition product built by two founders. Early stage: scope, build order and backend stack are approved (D13, D19, D20 in the decision log), but there is no application code yet. Ideas are not requirements.

## Current state

- Foundation assignment, **Phase 3 of 5: architecture, roadmaps and ADRs**. Phase 2 (product discovery) closed on 2026-12-17 (D26). Architecture drafts exist; ADRs 0001–0004 record the approved architecture decisions (`docs/adr/`); Roadmap A approved (`docs/roadmap-a.md`, D31); Roadmap B direction approved (`docs/roadmap-b.md`, D32). No application code yet; build in the order of Roadmap A, starting with M0, and only after the milestone's spec is merged.
- Decisions and their status live in `docs/decision-log.md`. Read it first; it is the source of truth.
- Discovery work (Phase 2, kept as history) lives in `docs/discovery/`; architecture drafts (Proposed) in `docs/architecture/`; architecture decision records in `docs/adr/`.
- Milestone specs live in `docs/specs/`, one per milestone; code for a milestone starts only after its spec is merged. First: `docs/specs/m0-foundation.md`.
- Machine setup for a founder: `docs/setup.md`.
- The founders' original brief (`prompt.md`) and machine-specific notes (`local/`) are kept out of version control.

## Phases

1. Environment and repository audit: done (2026-12-09).
2. Product discovery and research: done (2026-12-17, D26); outcomes recorded as D8–D26.
3. Architecture, Roadmap A (fast MVP), Roadmap B (long-term vision), ADRs: in progress; architecture drafts started (`docs/architecture/`); ADRs 0001–0004 written (`docs/adr/`); Roadmap A approved (`docs/roadmap-a.md`, D31); Roadmap B direction approved (`docs/roadmap-b.md`, D32).
4. Development environment and agent harness: after approval.
5. Verification and handover.

## Working rules

- The founders make product and architecture decisions. Label statements as Idea, Hypothesis, Finding, Recommendation, Proposed or Approved, and never turn an idea into a requirement without approval.
- Ask for approval before: product, architecture or stack decisions; MVP scope; system-level installs; global Claude Code or OS settings; external services, MCP servers or credentials; destructive actions; remote repository governance; deployments; anything costly.
- MVP first, one complete capability at a time. No fake implementations, no mocks presented as real integrations; never hide failing tests or suppress errors.
- Research findings need sources. Keep verified facts separate from assumptions.
- Keep the docs current: when new information (a finding, a correction, a decision) affects a document in `docs/` or these instructions, update that document in the same branch, and mark what was superseded instead of leaving contradictions.

## Language

- Conversation with the founders: Greek.
- Everything committed to the repository (code, docs, commit messages, pull requests): English (D8 in the decision log).

## Git and GitHub

- Never add AI attribution (D22): no `Co-authored-by: Claude` or `Co-authored-by: Anthropic` trailers, no "Generated with" lines, no AI identity as author. `attribution` in `.claude/settings.json` turns off Claude Code's defaults.
- Keep the configured human Git identity. Never change it, never commit or push without explicit approval, and never rewrite history.
- Use `gh` and git for GitHub, not a GitHub MCP server (D23: no MCP servers in the development tooling for now). Remote: `MiuMiuLabs/Healthify` (public since 2026-12-30, D36: everything pushed, including branches and pull requests, is visible to anyone; proprietary `LICENSE`, D33; organization on GitHub Free). It was recreated on 2026-12-30 with a clean history (D35); the old one is `MiuMiuLabs/Healthify-archive` (private). Clones made before that date must not push here: make a fresh clone (see `docs/setup.md`).

### Branches and pull requests (D6)

- Never commit or push to `main`. Every change goes on a short-lived branch from an up-to-date `main` and reaches `main` through a pull request that the other founder reviews.
- Branch names: `<type>/<short-kebab-description>`, for example `docs/round-2-decisions`. Types: `feat`, `fix`, `docs`, `chore`, `ci`, `refactor`, `test`, `spike` (time-boxed experiment, may be thrown away).
- One topic per branch and per pull request. Merge with squash, then delete the branch. Tag releases on `main` (`v0.1.0` for the demo).
- Start work with `git switch main`, then `git pull --ff-only` as a command of its own (see Sandbox below), then `git switch -c <branch>`. Never force-push a shared branch.
- Enforcement on GitHub Free is by convention: the `.githooks/pre-push` hook (enabled per clone with `git config core.hooksPath .githooks`) and deny rules in `.claude/settings.json`.

### Shared Claude Code setup (D7)

- `.claude/settings.json` and `.claude/hooks/guard.py` are shared through Git: sandbox, permission rules, credential protection and the guard hook. So are the project agents (`.claude/agents/`: `researcher`, `reviewer`) and skills (`.claude/skills/`: `decision-record`, `diagram-conventions`). Changes to them go through a pull request like any other change. Personal settings belong in `.claude/settings.local.json` (ignored) or the user's `~/.claude/settings.json`.
- Sandbox: `gh`, `git ls-remote/fetch/pull/push/clone`, `docker`, `npm` and `uv` run outside the sandbox only when the command stands alone. In a compound command (`a && b`, pipes, `cd`, redirects, heredocs) they run sandboxed and fail on network access.
- Inside the sandbox, protected paths such as `.claude/agents` and `.claude/skills` can appear as empty placeholders. A sandboxed `git merge` or `git checkout` that adds files there fails with "untracked working tree files would be overwritten"; a standalone `git pull --ff-only` works. Never stage, commit or delete the placeholders.
