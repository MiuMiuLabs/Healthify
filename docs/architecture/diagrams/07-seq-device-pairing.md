# 7. Sequence: device pairing

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

How a phone joins the WireGuard network of one laptop. Pairing proves the device only; the user then logs in through Keycloak (diagram 18). The pairing command, and where the WireGuard private key is generated, are undecided.

```mermaid
---
title: Healthify device pairing - Sequence (Proposed)
---
sequenceDiagram
    actor F as Founder
    participant CMD as Laptop pairing command (TBD)
    participant WG as WireGuard on laptop
    participant APP as Phone app

    F->>CMD: start pairing for a new device
    CMD->>WG: add a peer entry for the phone
    CMD-->>F: QR code with the WireGuard config for this peer
    F->>APP: scan QR code
    APP->>WG: bring up the tunnel
    alt handshake succeeds
        WG-->>APP: tunnel up
        Note over APP: next step: user login (diagram 18)
    else handshake fails (wrong network, firewall, stale config)
        WG-->>APP: no handshake
        Note over F: check the network, run the pairing command again
    end
```
