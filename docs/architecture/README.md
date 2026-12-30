# Architecture drafts

Status: **Proposed, for discussion**. Nothing here is approved or locked. This folder holds drafts for the second founder to review, challenge and correct. Items move to [`../decision-log.md`](../decision-log.md) only after both founders agree.

Scope: the full product in D13 (onboarding and calorie target, weekly plan, daily calorie counter, ingredient substitution, step counter, food logging, nearby venues), on the platform in D12 (Flutter app over WireGuard), the microservices architecture in D15, the build order in D19 and the backend stack in D20 (Python with FastAPI, PostgreSQL, Keycloak). Where a choice was not stated by the founders, it is listed under "Assumptions" below.

## Diagrams

Diagrams are Mermaid text, so they can be reviewed in pull requests. One diagram per file, one level per diagram (C4 vocabulary: context, container, component).

| # | File | What it shows | Level |
|---|---|---|---|
| 1 | [`01-context.md`](diagrams/01-context.md) | Healthify, its user and external systems | Context |
| 2 | [`02-container.md`](diagrams/02-container.md) | Phone, laptop stack, services, databases, external services | Container |
| 3 | [`03-deployment.md`](diagrams/03-deployment.md) | Docker networks, internet egress, published ports on one laptop | Container |
| 4 | [`04-credentials-trust.md`](diagrams/04-credentials-trust.md) | Trust zones and which credential protects which hop | Container |
| 5 | [`05-ai-brain-components.md`](diagrams/05-ai-brain-components.md) | Inside the ai-brain container | Component |
| 6 | [`06-mcp-tools-components.md`](diagrams/06-mcp-tools-components.md) | Inside the mcp-tools container | Component |
| 7 | [`07-seq-device-pairing.md`](diagrams/07-seq-device-pairing.md) | Pairing a phone with a laptop | Sequence |
| 8 | [`08-seq-chat-food-logging.md`](diagrams/08-seq-chat-food-logging.md) | Logging a meal through chat, with confirmation | Sequence |
| 9 | [`09-seq-nearby-venues.md`](diagrams/09-seq-nearby-venues.md) | Nearby venue search, including the Google failure path | Sequence |
| 10 | [`10-seq-ai-unavailable.md`](diagrams/10-seq-ai-unavailable.md) | Degraded mode when the AI sign-in has expired | Sequence |
| 11 | [`11-data-model.md`](diagrams/11-data-model.md) | Logical data model and data ownership | Data |
| 12 | [`12-seq-weekly-plan.md`](diagrams/12-seq-weekly-plan.md) | Onboarding, BMI and calorie target, weekly plan generation | Sequence |
| 13 | [`13-seq-substitution-chat.md`](diagrams/13-seq-substitution-chat.md) | Missing ingredient through chat: RAG recipe search, fallback to nearby shops or restaurants within the remaining budget | Sequence |
| 14 | [`14-seq-replace-meal-manual.md`](diagrams/14-seq-replace-meal-manual.md) | Replacing a planned meal from the Today tab (pencil, food search, amount) | Sequence |
| 15 | [`15-seq-tick-meal.md`](diagrams/15-seq-tick-meal.md) | Ticking a planned meal and updating the daily calorie counter | Sequence |
| 16 | [`16-seq-step-sync.md`](diagrams/16-seq-step-sync.md) | Step sync from HealthKit or Health Connect | Sequence |
| 17 | [`17-seq-walking-skeleton.md`](diagrams/17-seq-walking-skeleton.md) | Walking skeleton for feature 1: onboarding from Flutter to PostgreSQL | Sequence |
| 18 | [`18-seq-user-login.md`](diagrams/18-seq-user-login.md) | User login with Keycloak (OIDC, PKCE) and an authorised request | Sequence |

## Legend

| Style | Meaning |
|---|---|
| Blue | Service we build |
| Purple | Tool layer (MCP) |
| Green | Data store or volume |
| Grey | External system or person, or off-the-shelf software we run but do not build (Keycloak) |
| Yellow, dashed outline | Undecided (TBD) |
| Thick arrow | Crosses the network boundary from the phone |
| Dashed arrow | Optional, later, or undecided |

## Assumptions

These were chosen while drawing and were not stated by the founders. Each is open for challenge.

1. ~~TypeScript for the services~~ Replaced by D20: every service is Python with FastAPI.
2. Services follow D15 and D16. Each service with data has its own PostgreSQL (D17); places has none. *Now Approved as D16 and D17.*
3. Docker networks are split into `edge`, `core` (internal), `egress` and `data-*`. A Compose network marked `internal` has no internet access, so services that need it also join `egress`.
4. The gateway publishes a port only on the WireGuard address. That address must exist before Docker starts.
5. Write tools never write final data. They create a `pending` entry, and the app confirms it through the gateway, not through the AI.
6. Numbers on confirm cards come from services, not from model text.
7. Chat history belongs to user-log. ai-brain keeps only session state.
8. One user per laptop, because each founder runs their own stack.
9. Pairing uses a QR code with the WireGuard config. It proves the device only; the user proves identity by logging in to Keycloak (diagram 18), so the earlier device credential and pairing token are dropped. Where the private key is generated is undecided.
10. user-log is the only record of calories eaten. Ticking or replacing a planned meal makes meal-plan write a log entry there, so the daily counter cannot count a meal twice.
11. No Google Places content is stored. The restriction comes from [`../discovery/research.md`](../discovery/research.md) §3.2 and has not been re-checked.
12. RAG retrieval lives in nutrition with pgvector in its own PostgreSQL. *Now Approved as D17.* The recipe source and the embedding model are TBD.
13. Every flow has a manual in-app path and a chat path that call the same service endpoints. The manual path is built first, then the assistant.
14. The remaining calorie budget is computed by services (profile target minus user-log total), never by the model.
15. Steps are read on the phone from HealthKit or Health Connect and sent to activity; the sync trigger is TBD.
16. Keycloak runs as one more container with its own PostgreSQL, published on the WireGuard address next to the gateway so the phone can reach the login page.
17. The gateway verifies access tokens and forwards the verified user id; domain services trust that id only on the internal network and check data ownership themselves. How the gateway proves itself to services is still TBD (diagram 4).

## Open points

- **TLS inside the tunnel.** Android and iOS block plain HTTP by default, so the first requests probably need an exception or our own certificate. Known as a general platform rule, not yet tested here. Candidate for a spike. Idea (unverified): a private certificate authority created per laptop, with the app trusting only that certificate, so the gateway can speak HTTPS inside the tunnel without relying on the phone's system trust store.
- **Access outside the local network.** WireGuard over the LAN works only when phone and laptop share a network. Access from elsewhere needs port forwarding or a relay, which has not been discussed.
- **Where WireGuard runs**, on the host or in a container, and the effect on when the gateway address exists.
- **Location precision** sent to Google (location and health data, GDPR).
- **What the audit log may contain**, so that it never stores health values.
- ~~**Claude sign-in inside the container.**~~ Answered by spike S3 ([`../spikes/s3-claude-sign-in.md`](../spikes/s3-claude-sign-in.md)): each founder's own token, mounted as a secret (D37).
- **User and device records after Keycloak.** The data model (diagram 11) still gives user-log a `USER_ACCOUNT` and a `DEVICE` table from the time when the gateway issued device credentials. With Keycloak (assumptions 9, 16, 17) user accounts live in Keycloak and WireGuard peers live in the WireGuard config. Whether user-log keeps a local user record keyed by the Keycloak user id, and whether `DEVICE` is still needed, is undecided.
- **Food data and recipe sources.** The database engine is decided (D17); data source research is pending, with Greek sources named explicitly because the research tool only searches from the US.

## How to review

1. Render each diagram: paste the block into [mermaid.live](https://mermaid.live) or use the Markdown preview in VS Code. The syntax was checked by eye only until someone renders it. If one fails, report which file and the message.
2. Mark anything wrong, missing or over-designed as a pull request comment.
3. Say which assumptions you reject.

Conventions for these diagrams are in the `diagram-conventions` skill (`.claude/skills/diagram-conventions/SKILL.md`). Node IDs stay stable between revisions so diffs stay readable: `APP`, `WG`, `GW`, `BRAIN`, `TOOLS`, `NUT`, `PLA`, `LOG`, `PRO`, `MPL`, `ACT`, `DB`, `NDB`, `PDB`, `MDB`, `ADB`, `CREDS`, `IDP`, `KDB`.
