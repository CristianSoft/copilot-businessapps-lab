# 02 · Copilot Extensibility Map for Business Applications

> Which Copilot or agent option fits which Dynamics 365 / Power Platform scenario.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart TB
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    Q{"Where does the user work?"} -->|"Outlook / Teams / Word"| M["Microsoft 365 Copilot<br/>declarative agent · Cowork plugin ·<br/>Copilot for Sales/Service"]
    Q -->|"Inside D365 / model-driven app"| D["Copilot in D365 ·<br/>extend with Copilot Studio ·<br/>prebuilt D365 agents"]
    Q -->|"Website / phone / WhatsApp"| C["Copilot Studio agent ·<br/>Contact Center voice/digital"]
    Q -->|"No user: event-driven"| A["Autonomous agent ·<br/>agent flows · Foundry agent"]:::accent
    Q -->|"Developer / engineer"| F["Agent factory ·<br/>GitHub Copilot · MCP tools"]:::accent
```

| Scenario | Best option | Lab experiment |
|---|---|---|
| Lawyers analyse contracts while drafting in Word/Outlook | Microsoft 365 Copilot **Cowork plugin** with an MCP server and skill | EXP-01 |
| Sellers see CRM context in Outlook | Microsoft 365 Copilot for Sales | — |
| Representatives get summaries and answers in the case | Copilot in Customer Service (+ Copilot Studio extensions) | — |
| Customers self-serve on the web or phone | Copilot Studio agent on Contact Center channels | — |
| Engineering work (stories → design → code → tests) | An **agent factory** with a human approval gate | EXP-02 |
| An agent submits and tracks engineering work for users | Copilot Studio + **MCP** to the factory | EXP-03 |

## Building blocks I reuse across experiments

| Block | Why |
|---|---|
| **MCP servers** | One tool contract for Copilot Studio, Microsoft 365 Copilot (Cowork) and Foundry agents |
| **Mock model providers** | Deterministic, offline runs for tests and demos |
| **Hash-chained audit trail** | Evidence of every agent action |
| **Human approval gate** | People stay accountable for changes |
| **Per-client isolation** | Client data never mixes |

*Engineer Verduga*
