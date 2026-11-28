# 05 · Evaluation and Responsible AI

## 1. Evaluation layers

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart LR
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    U["Unit / contract tests<br/>(offline, every commit)"] --> D["Deterministic checks<br/>(every run)"]
    D --> R["Reviewer acceptance<br/>(at the gate)"]:::accent
    R --> P["Production signals<br/>rejections · rework · cost"]
```

| Layer | Example in the factory | Metric |
|---|---|---|
| Contract tests | JSON outputs parse; artifacts exist; release blocked without approval | Pass rate = 100 % |
| Deterministic checks | Prefix, secrets, recursion guard, test coverage | 0 HIGH findings at release |
| Reviewer acceptance | Engineer approves or rejects with a note | First-pass approval rate |
| Production signals | Rejection reasons, cost per run, lead time | Trend over time |

## 2. Responsible AI in the lab

| Principle | Control |
|---|---|
| Accountability | A named approver on every release; the audit trail records the decision |
| Transparency | All artifacts, prompts' context (standards, lessons) and findings are visible at the gate |
| Privacy & security | Per-client vaults, prohibited-term detection, no secrets, keyless Entra ID to Foundry |
| Reliability & safety | Deterministic checks around model output; budget limits; offline tests |
| Fairness & inclusiveness | Not applicable to engineering artifacts; applies to the agents the factory builds (covered by the client's standards) |

## 3. Known limitations

- The mock provider proves the **controls and flow**, not the quality of real model output. Quality needs evaluation runs with Foundry and reviewer scoring.
- Prompt injection defences are basic (instructions plus auditor checks). Production use would add Azure AI Content Safety / Prompt Shields.
- Isolation is at the folder level. Production would use separate storage accounts and identities per client.

*Engineer Verduga*
