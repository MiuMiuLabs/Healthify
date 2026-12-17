# ADR 0002: Build the client in Flutter and reach the laptop stack over WireGuard

Status: Approved (records D12, which superseded P8, in [`../decision-log.md`](../decision-log.md); this ADR adds context, no new decision)
Date: 2026-12-17

## Context and problem statement

The scope (D13) includes a step counter, location-based venue search and a chat assistant. The backend runs only on a founder's laptop (D11) with no hosting budget (D21). The client must run on the founders' own iOS and Android phones and reach that laptop safely.

## Decision drivers

- Step counting needs native sensor and health APIs (HealthKit, Health Connect); a browser or PWA cannot provide them reliably ([`round2-discussion-mobile-ai.md`](../discovery/round2-discussion-mobile-ai.md) §4).
- One codebase for iOS and Android, built by two part-time founders.
- The founders have a Mac, so iOS builds are possible (corrects [`mvp-candidates.md`](../discovery/mvp-candidates.md) §6).
- The laptop must not be exposed to the public internet; no paid relay or hosting (D21).

## Considered options

Client:

1. Web app or PWA (former P8): fastest start, but no reliable step counting.
2. Separate native apps (Swift, Kotlin): best platform access, double the work.
3. React Native: cross-platform; listed for completeness, not discussed by the founders.
4. Flutter (chosen).

Connection to the laptop:

- a. Plain HTTP on the local network: no encryption and no control over which devices connect.
- b. Cloudflare Tunnel: reachable from anywhere, but traffic passes through a third party and a public hostname exists. These reasons are inferred; the decision log records only the choice.
- c. WireGuard with device pairing (chosen).

## Decision outcome

Flutter for iOS and Android, connecting to the laptop through a WireGuard tunnel after the phone is paired by QR code. The gateway, and Keycloak's login page, listen only on the WireGuard address. Pairing proves the device; the user proves identity by logging in to Keycloak (ADR 0003).

## Consequences

Good:

- Native access to step data and location; one codebase.
- Only paired devices can reach the stack; nothing is published to the internet.

Bad:

- Platform tooling: Apple signing, Xcode on the Mac, Android SDK setup.
- Works only while phone and laptop share a network, until remote access is designed.
- The WireGuard address must exist before Docker starts the gateway.

Risks (open points in [`../architecture/README.md`](../architecture/README.md)):

- TLS inside the tunnel: iOS and Android block plain HTTP by default. Untested; spike candidate.
- Where WireGuard runs (host or container) and where the private key is generated.
- Access outside the local network (port forwarding or relay) is not discussed. This limits demos away from home.

## Confirmation

- A paired phone calls one gateway endpoint over the tunnel (feature 1, D19), and completes the Keycloak login once Keycloak is added before feature 2 (D20).
- An unpaired device on the same network cannot reach the gateway.
- Steps read from HealthKit and Health Connect reach the activity service (feature 3).

## Sources

- [`../decision-log.md`](../decision-log.md): D11, D12, D13, D19, D20, D21; P8 (superseded)
- [`../discovery/round2-discussion-mobile-ai.md`](../discovery/round2-discussion-mobile-ai.md) §2–§4; [`../discovery/mvp-candidates.md`](../discovery/mvp-candidates.md) §6 (history)
- [`../architecture/README.md`](../architecture/README.md): assumptions 4, 9, 16; open points
