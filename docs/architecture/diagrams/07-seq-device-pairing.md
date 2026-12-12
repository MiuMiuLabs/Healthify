# 7. Sequence: device pairing

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

How a phone becomes a trusted client of one laptop. The pairing command, and where the WireGuard private key is generated, are undecided.

```mermaid
---
title: Healthify device pairing - Sequence (Proposed)
---
sequenceDiagram
    actor F as Founder
    participant CMD as Laptop pairing command (TBD)
    participant WG as WireGuard on laptop
    participant GW as gateway
    participant APP as Phone app

    F->>CMD: start pairing for a new device
    CMD->>WG: add a peer entry for the phone
    CMD->>GW: create single-use pairing token with short expiry
    CMD-->>F: QR code with WireGuard config and pairing token
    F->>APP: scan QR code
    APP->>WG: bring up the tunnel
    APP->>GW: pair request with the pairing token
    GW->>GW: check token: known, unused, not expired
    alt token valid
        GW-->>APP: device credential
        Note over GW: token invalidated, device stored
    else token invalid or expired
        GW-->>APP: 401 pairing rejected
        Note over F: run the pairing command again
    end
    Note over APP,GW: later requests carry the device credential
```
