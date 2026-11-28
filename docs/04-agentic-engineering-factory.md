# 04 · The Agentic Engineering Factory

> AI agents do the engineering. Microsoft specialists lead and approve every change.

## 1. The idea

Dynamics 365 delivery is a production line: meetings become requirements, requirements become designs, designs become code and configuration, code is tested, checked for compliance, documented, deployed and operated. Every station has repeatable patterns, which makes it a good fit for specialised AI workers. What must **not** be automated away is judgement and accountability, so the factory puts an engineer at the gate.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart TB
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    subgraph MGMT["MANAGEMENT FLOOR · agents that improve the factory"]
        EVO["Evolution"]
        AUD["Auditor"]:::accent
        ECO["Economics"]:::accent
    end
    subgraph PROD["PRODUCTION FLOOR · AI workers"]
        ORC["Orchestrator"]:::accent
        W["Plan → Design → Build → Test → Deploy → Operate"]
    end
    subgraph FND["FOUNDATION · secure data platform"]
        HUB["Runs &amp; approvals"]
        VAULT["Client vaults"]:::accent
        MEM["Knowledge &amp; memory"]
        TRAIL["Audit trail"]:::accent
    end
    MGMT -.-> PROD
    PROD --> FND
```

## 2. Full design vs. the mini factory

| Capability | Full factory (RA-04) | Mini Agent Factory (this lab) |
|---|---|---|
| Workers | 11 (meeting intelligence → incident analysis) | 6 (requirements, architecture, development, QA, compliance, documentation) |
| Orchestrator | Plans and routes, parallel work | Plans and routes sequentially, resumable |
| Human gate | Engineer approval in a VS Code workspace | CLI / MCP approval with a named engineer |
| Management floor | Evolution, Auditor, Economics agents | Auditor + Economics (Evolution on the roadmap) |
| Client isolation | Separate tenants, per-client vaults | Per-client vault folders with a path guard; provider allow-list |
| Audit | Central audit service | Hash-chained JSONL per client |
| Models | Frontier models via Microsoft Foundry | Microsoft Foundry (Entra ID) or offline mock |
| Interfaces | VS Code extension, Teams, Jira/Azure DevOps | CLI + MCP server (Copilot Studio / M365 Copilot) |

## 3. Principles

1. **Humans approve every change.** No artifact leaves the factory without an engineer's decision, recorded with their name.
2. **Client data never mixes.** Isolation by construction, and an auditor that looks for leaks.
3. **The factory improves itself.** Decisions become lessons that change the next run.
4. **Economics are measured.** Cost versus value per run, per client, per month.

## 4. Where AI helps most, and where it doesn't

| High leverage | Keep human-led |
|---|---|
| First drafts of stories, designs, tests, docs | Scope decisions and trade-offs with the client |
| Consistency checks (prefixes, coverage, secrets) | Final architecture decisions |
| Boilerplate code and configuration | Security and compliance sign-off |
| Summaries of runs and findings | Go-live decisions |

*Engineer Verduga*
