# copilot-businessapps-lab

**Practical and experimental scenarios for integrating Copilot, AI agents and generative AI into Microsoft Business Applications, Dynamics 365 and Power Platform solutions, for enterprise productivity and automation.**

Author: **Engineer Verduga**

---

This is my hands-on lab. Every experiment starts from a business problem, is built as working code, and ends with what I learned: what worked, what didn't, and what I would do in production. The flagship project is the **Mini Agent Factory**, a small, runnable version of an agentic engineering factory for Dynamics 365 delivery: AI agents do the engineering, and an engineer approves every change.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart LR
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    E1["EXP-01<br/>Copilot Cowork plugin<br/>contract analysis (MCP)"]
    E2["EXP-02<br/>Mini Agent Factory<br/>AI workers + human gate"]:::accent
    E3["EXP-03<br/>Copilot drives the factory<br/>through MCP"]
    E1 --> E3
    E2 --> E3
```

## Experiments

| ID | Experiment | Status | Code | Write-up |
|---|---|---|---|---|
| EXP-01 | Microsoft 365 Copilot Cowork plugin with an MCP server: contract analysis skill | Working starter | [copilot-cowork-plugin/](copilot-cowork-plugin/) | [EXP-01](technical/experiments/exp-01-cowork-contract-analysis.md) |
| **EXP-02** | **Mini Agent Factory**: orchestrator, 6 AI workers, approval gate, client vaults, audit trail, economics | **Working, 11 tests** | [code/mini-agent-factory/](code/mini-agent-factory/) | [EXP-02](technical/experiments/exp-02-mini-agent-factory.md) |
| EXP-03 | Copilot Studio agent that submits tickets to the factory and reports status through MCP | Working (local) | [factory/mcp_server.py](code/mini-agent-factory/factory/mcp_server.py) | [EXP-03](technical/experiments/exp-03-copilot-drives-the-factory.md) |

## Repository structure

| Folder | Content |
|---|---|
| [docs/](docs/) | Lab method, Copilot extensibility map, agent design playbook, the agentic factory concept, evaluation and responsible AI |
| [technical/](technical/) | Experiment write-ups, the factory's technical architecture, runbooks |
| [code/mini-agent-factory/](code/mini-agent-factory/) | The flagship project (Python) |
| [copilot-cowork-plugin/](copilot-cowork-plugin/) | Copilot Cowork plugin starter (TypeScript, MCP) |
| [pdf/](pdf/) | The latest consolidated PDF edition |

## Quick start: run the factory in two minutes

```bash
cd code/mini-agent-factory
pip install -e .[dev]
python -m factory run --client contoso --ticket tickets/T-1001-warranty-claims.md
python -m factory approve --client contoso --run <run-id> --by "Engineer Verduga"
pytest
```

CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs the factory tests, an offline smoke run with audit verification, and the plugin's manifest validation, build and tests on every push.

## Related repositories

- **businessapps-architecture-portal**: the architecture behind these experiments (RA-04 is the full factory reference architecture).
- **d365fo-integration-patterns**: integration patterns used by the factory's ERP scenarios.
- **microsoft-certification-notes**: the AB-series study guides (AB-620 and AB-100 cover these skills).

---

© Engineer Verduga
