# 03 · Agent Design Playbook

> Ten rules I apply to every agent, with the lab code that implements each one.

| # | Rule | Why | Where in the lab |
|---|---|---|---|
| 1 | **One job per agent** | Clear routing, easy evaluation | Six single-purpose workers in `factory/agents.py` |
| 2 | **Structured output contracts** | Downstream steps can validate and use the output | Requirements, development, QA and compliance return JSON schemas |
| 3 | **Treat inputs as data, not instructions** | Defends against prompt injection | The requirements prompt says so explicitly; the auditor flags anomalies |
| 4 | **Deterministic checks around the model** | Some rules must never depend on a model | `ComplianceAgent.deterministic_checks` (prefix, secrets, recursion guard) |
| 5 | **Human approval before impact** | Accountability | Orchestrator gate; `ApprovalRequired` on release |
| 6 | **Least privilege and isolation** | Limit the blast radius | `ClientVault` path guard; provider allow-list per client |
| 7 | **Everything is audited** | Trust and forensics | `AuditTrail` with a hash chain |
| 8 | **Measure cost from day one** | AI spend scales with usage | `EconomicsAgent` per call, per stage, per run; budget enforcement |
| 9 | **Learn from decisions** | Each rejection improves the next run | Lessons in client memory, injected into prompts |
| 10 | **Test offline, evaluate online** | Fast CI plus real quality data | Mock provider tests; Foundry runs evaluated by reviewers |

## Agent spec template

```yaml
name: qa-agent
purpose: Write test cases that cover every user story, including negative and security tests.
inputs: [requirements.json, solution files]
output_contract: {test_cases: [{id, story_id, title, steps, expected, type}]}
guardrails:
  - every story_id must appear in at least one test case (auditor coverage check)
  - no production data in test steps
model: gpt-4.1-mini (Foundry) | mock (offline)
evaluation: coverage = 100 %, reviewer acceptance ≥ 90 %
owner: Engineer Verduga
```

*Engineer Verduga*
