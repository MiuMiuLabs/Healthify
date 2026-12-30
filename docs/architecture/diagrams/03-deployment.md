# 3. Deployment and networks on one laptop

Status: **Proposed, for discussion** · Level: container · See [README](../README.md) for legend and assumptions.

Which containers can reach the internet, which network each one joins, and what is published to the WireGuard address. The network split is an assumption (README, assumption 3).

```mermaid
---
title: Healthify laptop deployment and networks - Container (Proposed)
---
flowchart LR
    PH["Phone<br/>WireGuard client + Flutter app"]

    subgraph HOST["Founder laptop (host OS)"]
        FW["Host firewall<br/>allow WireGuard UDP only<br/>rules TBD"]
        WGI["WireGuard interface<br/>on the laptop, host or container TBD<br/>one peer per device"]

        subgraph DOCKER["Docker Engine + Compose"]
            subgraph PUB["Published only on the WireGuard address"]
                GW["gateway<br/>networks: edge, core"]
            end
            subgraph PUB2["Published only on the WireGuard address (login)"]
                IDP["identity provider (Keycloak)<br/>networks: edge, data-idp"]
            end
            subgraph NOEGR["No internet egress (internal networks)"]
                TOOLS["mcp-tools<br/>networks: core"]
                LOG["user-log<br/>networks: core, data-log"]
                DB[("user-log database<br/>networks: data-log")]
                NDB[("nutrition store<br/>networks: data-nut")]
                PRO["profile<br/>networks: core, data-pro"]
                MPL["meal-plan<br/>networks: core, data-mpl"]
                ACT["activity<br/>networks: core, data-act"]
                PDB[("profile database<br/>networks: data-pro")]
                MDB[("meal-plan database<br/>networks: data-mpl")]
                ADB[("activity database<br/>networks: data-act")]
                KDB[("Keycloak database<br/>networks: data-idp")]
            end
            subgraph EGR["Internet egress allowed"]
                BRAIN["ai-brain<br/>networks: core, egress"]
                PLA["places<br/>networks: core, egress"]
                NUT["nutrition<br/>networks: core, egress, data-nut"]
            end
        end
        VOL[("Claude token<br/>Compose secret")]
    end

    ANTH["Anthropic"]
    GPL["Google Places API (New)"]
    FOOD["Food data source<br/>TBD"]

    PH ==>|"WireGuard UDP over the local network"| FW
    FW --> WGI
    WGI -->|"tunnel traffic to the published gateway port"| GW
    WGI -->|"tunnel traffic to the published login port"| IDP
    GW -->|"edge network, JWKS"| IDP
    IDP -->|"data-idp network"| KDB
    GW -->|"core network"| BRAIN
    GW -->|"core network"| LOG
    GW -->|"core network"| NUT
    GW -->|"core network"| PLA
    BRAIN -->|"core network, MCP over HTTP"| TOOLS
    TOOLS -->|"core network, REST"| NUT
    TOOLS -->|"core network, REST"| PLA
    TOOLS -->|"core network, REST"| LOG
    GW -->|"core network"| PRO
    GW -->|"core network"| MPL
    GW -->|"core network"| ACT
    TOOLS -->|"core network, REST"| PRO
    TOOLS -->|"core network, REST"| MPL
    MPL -->|"core network, REST"| NUT
    MPL -->|"core network, REST"| PRO
    MPL -->|"core network, REST"| LOG
    PRO -->|"data-pro network"| PDB
    MPL -->|"data-mpl network"| MDB
    ACT -->|"data-act network"| ADB
    LOG -->|"data-log network"| DB
    NUT -->|"data-nut network"| NDB
    VOL -.->|"mount"| BRAIN
    BRAIN -->|"egress: HTTPS"| ANTH
    PLA -->|"egress: HTTPS"| GPL
    NUT -.->|"egress: TBD"| FOOD

    classDef service fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef tool fill:#ede9fe,stroke:#6d28d9,color:#0f172a
    classDef data fill:#dcfce7,stroke:#15803d,color:#0f172a
    classDef external fill:#e5e7eb,stroke:#4b5563,color:#0f172a
    classDef tbd fill:#fef9c3,stroke:#a16207,stroke-dasharray:5 5,color:#0f172a
    class GW,LOG,BRAIN,PLA,PRO,MPL,ACT,NUT service
    class IDP external
    class TOOLS tool
    class DB,NDB,VOL,PDB,MDB,ADB,KDB data
    class PH,ANTH,GPL external
    class FW,WGI,FOOD tbd
```
