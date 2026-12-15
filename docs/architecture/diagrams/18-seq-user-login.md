# 18. Sequence: user login (OIDC with Keycloak)

Status: **Proposed, for discussion** · Level: flow · See [README](../README.md) for legend and assumptions.

How the user logs in after pairing (diagram 7) and how every later request is authorised. Added before feature 2 (D19, D20). The app uses Authorization Code with PKCE (RFC 8252) through `flutter_appauth`; it never handles the password. Token lifetimes, the redirect URI scheme and the realm and client names are TBD.

```mermaid
---
title: Healthify user login and authorised request - Sequence (Proposed)
---
sequenceDiagram
    actor U as User
    participant APP as Flutter app
    participant IDP as Keycloak
    participant GW as gateway (FastAPI)
    participant SVC as domain service (for example profile)

    U->>APP: taps "log in"
    APP->>APP: create PKCE verifier and challenge
    APP->>IDP: open system browser: authorize request with challenge (over WireGuard)
    U->>IDP: enters credentials on the Keycloak page
    IDP-->>APP: redirect with authorization code
    APP->>IDP: token request with code and verifier
    IDP-->>APP: access token (short-lived) and refresh token
    APP->>APP: store tokens in platform secure storage

    APP->>GW: REST request with bearer access token
    GW->>GW: verify signature with cached JWKS, expiry, audience
    alt token valid
        GW->>SVC: request with the verified user id
        SVC->>SVC: check the data belongs to this user id
        SVC-->>GW: 200
        GW-->>APP: 200
    else token expired
        GW-->>APP: 401
        APP->>IDP: refresh token request
        alt refresh accepted
            IDP-->>APP: new access token
            APP->>GW: retry the request once
        else refresh rejected
            IDP-->>APP: error
            APP-->>U: ask the user to log in again
        end
    end
```
