# EXP-03 · Copilot Drives the Factory through MCP

## Question
Can a project manager or engineer use **Copilot Studio** (or Microsoft 365 Copilot) in natural language to submit work to the factory and follow its progress, without weakening the human approval gate?

## Design

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Segoe UI, Inter, sans-serif','primaryColor':'#ffffff','primaryTextColor':'#1b2240','primaryBorderColor':'#1b2240','lineColor':'#5b5bd6','secondaryColor':'#eef0fb','tertiaryColor':'#f6f7fb'}}}%%
sequenceDiagram
    actor PM as Project manager (Teams)
    participant CS as Copilot Studio agent
    participant M as Factory MCP server
    participant F as Factory
    PM->>CS: "Create a ticket for Contoso: warranty claims with manager approval over $500"
    CS->>M: submit_ticket(client_id, ticket_id, title, description)
    M->>F: Orchestrator.submit()
    F-->>M: awaiting_approval + findings + cost
    M-->>CS: run summary
    CS-->>PM: "Run run-… is waiting for engineering approval. 0 findings, $0.005."
    PM->>CS: "Status of that run tomorrow?"
    CS->>M: get_run(client_id, run_id)
```

## MCP tools

| Tool | Behaviour | Guardrail |
|---|---|---|
| `submit_ticket` | Starts a run; always stops at the gate | Client provider policy, budget |
| `get_run` / `list_runs` | Read-only status | Scoped to one client id per call |
| `approve_run` | Approves on behalf of a **named engineer** | The description tells the agent to call it only on explicit approval; production should restrict this tool to engineers' identities (Entra ID) |

## Setup
1. `pip install -e .[mcp]` → `python -m factory.mcp_server` (port 8765).
2. Expose it with a dev tunnel for testing, or deploy it to Azure Container Apps (see the runbook).
3. Copilot Studio → agent → **Tools → Add a tool → Model Context Protocol** → URL `https://<host>/mcp`.
4. Agent instructions: *"Use submit_ticket to create factory work. Never call approve_run unless the user states they are the approving engineer and gives their name."*

## Results
- The server starts and exposes four tools with typed schemas (verified locally with the MCP v1 SDK).
- Approvals remain explicit and named, and they are recorded in the audit trail with the approver.

## Next steps
- Enforce approver identity with Entra ID: only members of an *Engineers* group may call `approve_run`.
- Publish the agent to Teams with SSO, and pass the user's identity to the MCP server.

*Engineer Verduga*
