# Solution Design · T-1001

## Context
Warranty claim management: 4 user stories across 2 entities.

## Components
```mermaid
flowchart LR
    U(["Service representative"]) --> APP["Model-driven app<br/>Contoso Field Services"]
    APP --> T0[("ctso_warrantyclaim")]
    APP --> T1[("ctso_productregistration")]
    APP --> PLG["Dataverse plug-in<br/>validation (server-side)"]
    APP --> AG["Copilot Studio agent<br/>status questions"]
```

## Data model
- `ctso_warrantyclaim`
- `ctso_productregistration`

## Business logic placement
| Rule | Where | Why |
|---|---|---|
| Mandatory data and validation | Plug-in, PreOperation | Must hold for every channel (app, API, agent) |
| Show/hide fields | Business rule | No code, UX only |
| Notifications | Cloud flow | Asynchronous, low-code |

## Security
- Role `CTSO Service Representative`: create/read/write own business unit.
- Role `CTSO Service Manager`: organisation read, approve exceptions.

## ADR-1 · Validation in a plug-in, not in form scripts
Validation must apply to imports, integrations and Copilot Studio agents, so it is implemented server-side.
