# Mini Agent Factory · Technical Architecture

## 1. Component view

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
flowchart TB
    classDef accent fill:#eef0fb,stroke:#5b5bd6,stroke-width:1.5px,color:#1b2240
    CLI["cli.py<br/>engineer workspace"] --> ORC
    MCP["mcp_server.py<br/>Copilot / agents"] --> ORC
    ORC["orchestrator.py<br/>plan · route · gate · release"]:::accent
    ORC --> WK["agents.py<br/>6 workers"]
    ORC --> MG["management.py<br/>auditor · economics"]
    WK --> LLM["llm.py<br/>MockLLM · FoundryLLM"]
    ORC --> V["vault.py<br/>ClientVault (isolation)"]:::accent
    ORC --> AU["audit.py<br/>hash-chained trail"]:::accent
    LLM -->|"Entra ID token"| FDY["Microsoft Foundry<br/>model deployment"]
```

## 2. Run lifecycle

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
stateDiagram-v2
    [*] --> in_progress: submit(ticket)
    in_progress --> awaiting_approval: compliance done
    in_progress --> failed: error / budget exceeded
    awaiting_approval --> approved: approve(engineer)
    awaiting_approval --> rejected: reject(engineer, note)
    approved --> released: documentation + release package
    rejected --> [*]: lesson saved to client memory
    released --> [*]: lesson saved to client memory
```

## 3. Sequence of one run

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
sequenceDiagram
    autonumber
    actor E as Engineer
    participant O as Orchestrator
    participant W as Worker (×5)
    participant L as LLM (Foundry / mock)
    participant A as Auditor + Economics
    participant V as Client vault + audit
    E->>O: run --client contoso --ticket T-1001
    O->>V: check provider policy · record run_started
    loop requirements → architecture → development → qa → compliance
        O->>W: run(context of THIS client only)
        W->>L: system prompt + standards + lessons + inputs
        L-->>W: output (JSON / Markdown) + token usage
        W-->>O: artifacts
        O->>A: price the call (budget) · review artifacts
        O->>V: write artifacts · audit events (sha256)
    end
    O->>A: coverage check (every story has tests)
    O-->>E: ⏸ awaiting approval + findings
    E->>O: approve --by "Engineer Verduga"
    O->>V: audit approval_decision
    O->>W: documentation
    O->>V: release package + manifest (sha256) · lesson
    O-->>E: released
```

## 4. Data layout (per client)

```text
workspaces/<client>/
├── runs/<run-id>/
│   ├── state.json                 # RunState (resumable)
│   ├── artifacts.index.json       # artifacts with structured data
│   └── artifacts/                 # 01-requirements.md … 06-release-notes.md, 03-solution/*
├── deliverables/<run-id>/         # released package + manifest.json (sha256 per file)
├── audit/audit.jsonl              # hash-chained events
└── memory/lessons.jsonl           # lessons learned → next runs' prompts
```

## 5. Security model

| Threat | Control | Code |
|---|---|---|
| Cross-client data access | Vault path guard, client id validation, a fresh vault per run | `ClientVault.path`, `_SAFE_ID` |
| Cross-client leakage in outputs | Prohibited terms per client checked by the auditor | `AuditorAgent.review` |
| Unapproved changes | Release requires an approved state and a named approver | `_release` → `ApprovalRequired` |
| Tampering with history | SHA-256 hash chain | `AuditTrail.verify` |
| Secrets in generated code | Regex checks (auditor + compliance) | `_SECRET_PATTERNS`, `deterministic_checks` |
| Runaway cost | Per-client budget, 80 % warning | `EconomicsAgent.charge` |
| Credential exposure to models | Keyless Entra ID auth to Foundry | `FoundryLLM` |
| Unapproved model use | Provider allow-list per client | `Orchestrator.submit` |

## 6. Extension points

| Extend | How |
|---|---|
| A new worker | Subclass `Agent` (prompt, mock, `to_artifacts`), add it to `WORKERS` and to `PLAN` |
| A new provider | Implement `complete(system, user, *, mock, json_mode)` returning an `LLMResponse` |
| A new client | Add `clients/<id>/client.json` (standards, budget, providers, prohibited terms) |
| New checks | Add rules to `AuditorAgent.review` or `ComplianceAgent.deterministic_checks` |

*Engineer Verduga*
