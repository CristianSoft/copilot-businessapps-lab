# Mini Agent Factory

**A small, runnable agentic engineering factory for Dynamics 365 and Power Platform delivery.** AI agents do the engineering; an engineer leads and approves every change.

Author: **Engineer Verduga**

This is a scaled-down implementation of the *agentic engineering factory* reference architecture (RA-04 in my *businessapps-architecture-portal*). It keeps every control of the full design: an orchestrator, specialised AI workers, a human approval gate, isolated client vaults, a tamper-evident audit trail, measured economics, an auditor on the management floor, and an MCP interface so Copilot can drive it.

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart LR
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    ENG(["Engineer<br/>CLI · Copilot via MCP"]) -->|ticket| ORC["Orchestrator<br/>plans &amp; routes"]:::accent
    ORC --> R["Requirements"] --> A["Architecture"] --> D["Development"] --> Q["QA"] --> C["Compliance"]
    C --> G{"Human<br/>approval gate"}:::accent
    G -->|approved| DOC["Documentation"] --> REL["Release package<br/>+ manifest"]
    G -->|rejected| MEM["Lesson → client memory"]
    AUD["Auditor agent"] -.->|reviews every artifact| G
    ECO["Economics agent"] -.->|cost vs. budget| ORC
```

## What each part does

| Part | Module | Responsibility |
|---|---|---|
| **Orchestrator** | `factory/orchestrator.py` | Plans the run, routes work through the production line, persists state, stops at the gate, resumes after approval, packages the release |
| **Requirements agent** | `factory/agents.py` | Ticket → user stories with acceptance criteria, entities, open questions (JSON) |
| **Architecture agent** | `factory/agents.py` | Solution design with a Mermaid diagram, logic placement, security roles, an ADR |
| **Development agent** | `factory/agents.py` | Dataverse table definitions (client prefix) + a C# PreOperation validation plug-in |
| **QA agent** | `factory/agents.py` | Test cases covering every story: functional, negative and security |
| **Compliance agent** | `factory/agents.py` | Deterministic checks (prefix, secrets, recursion guard) + LLM review against the client's standards |
| **Documentation agent** | `factory/agents.py` | Release notes and user guidance, only after approval |
| **Auditor agent** | `factory/management.py` | Reviews every artifact: secrets, cross-client terms, missing acceptance criteria, test coverage, HIGH findings |
| **Economics agent** | `factory/management.py` | Prices every model call, enforces the client budget, warns at 80 % |
| **Client vault** | `factory/vault.py` | One isolated workspace per client. Path traversal is refused, and lessons learned are kept per client |
| **Audit trail** | `factory/audit.py` | Hash-chained JSONL of every event: editing any line is detected |
| **Model providers** | `factory/llm.py` | `mock` (offline, deterministic) or `foundry` (Microsoft Foundry / Azure OpenAI with Entra ID, no keys) |
| **MCP server** | `factory/mcp_server.py` | `submit_ticket`, `get_run`, `list_runs`, `approve_run` for Copilot Studio / Microsoft 365 Copilot |

## Run it (offline, two minutes)

```bash
cd code/mini-agent-factory
python -m venv .venv && . .venv/Scripts/activate      # Windows; use .venv/bin/activate on macOS/Linux
pip install -e .[dev]

python -m factory run --client contoso --ticket tickets/T-1001-warranty-claims.md
# ⏸ the run stops at the approval gate and prints the auditor's findings

python -m factory approve --client contoso --run <run-id> --by "Engineer Verduga" --note "Design and tests reviewed"
python -m factory audit --client contoso --verify       # ✓ audit trail intact
pytest                                                  # 11 tests
```

A real run of `T-1001` is stored in [examples/T-1001-contoso/](examples/T-1001-contoso/): requirements, design, tables, plug-in, test plan, compliance review, release notes, the release manifest with SHA-256 hashes, and the audit trail. *It was produced with the offline mock provider, so the content is deterministic template output that shows the shape of each artifact.*

## Run it with Microsoft Foundry

```bash
pip install -e .[foundry]
export FOUNDRY_ENDPOINT="https://<your-resource>.openai.azure.com"
export FOUNDRY_DEPLOYMENT="gpt-4.1-mini"        # your deployment name
az login                                         # keyless: Entra ID token (or set FOUNDRY_API_KEY)
python -m factory run --client contoso --ticket tickets/T-1001-warranty-claims.md --provider foundry
```

Each client decides which providers are allowed (`clients/<id>/client.json` → `allowed_providers`). For example, *Fabrikam* (regulated) only allows `mock` until its data processing agreement covers model use.

## Drive it from Copilot (MCP)

```bash
pip install -e .[mcp]
python -m factory.mcp_server        # http://localhost:8765/mcp
```

In Copilot Studio, add a **Model Context Protocol** tool pointing at the server. The agent can submit tickets and report status. `approve_run` requires a named engineer, so the gate stays human.

## Controls mapped to the factory principles

| Principle | How it is enforced in code | Test |
|---|---|---|
| Humans approve every change | `_release()` raises `ApprovalRequired` unless the run is approved by a named engineer | `test_release_without_approval_is_impossible` |
| Client data never mixes | `ClientVault.path()` refuses paths outside the client folder; the auditor flags other clients' terms | `test_client_isolation`, `test_cross_client_leak_is_flagged` |
| Improves itself continuously | Rejections and releases write lessons to client memory, which feed the next run's prompts | `test_reject_records_lesson` |
| Measured economics | Every call is priced; the budget is enforced; the cost is stored per stage and per run | `test_budget_is_enforced` |
| Every action traceable | Hash-chained audit trail | `test_audit_trail_is_tamper_evident` |
| Model policy per client | `allowed_providers` checked before a run starts | `test_provider_policy_per_client` |

## Project layout

```text
mini-agent-factory/
├── factory/            orchestrator, agents, management floor, vault, audit, LLM providers, CLI, MCP server
├── clients/            onboarded clients (standards, budget, allowed providers, prohibited terms)
├── tickets/            sample tickets
├── examples/           a real run's deliverables + audit trail
├── tests/              end-to-end tests (offline)
└── workspaces/         created at runtime: one isolated vault per client (git-ignored)
```

## Roadmap

- Evolution agent: read Microsoft release-wave notes and propose updates to client standards.
- Azure deployment: Container Apps + Key Vault + Entra ID, with the vault on per-client storage accounts.
- Real ALM hand-off: the release stage opens a pull request with the solution files instead of a local package.

*Engineer Verduga*
