# EXP-02 · Mini Agent Factory

## Question
Can specialised AI agents produce a reviewable Dynamics 365 change package (requirements, design, Dataverse tables, a plug-in, tests, a compliance review and release notes) from a ticket, **while an engineer keeps full control**, client data stays isolated, and every action and dollar is accounted for?

## Hypothesis
If each agent has one job and a structured output contract, and deterministic controls wrap the models (gate, isolation, audit, budget), then the factory can draft most of a change package while the engineer's effort shifts from writing to reviewing.

## Design
See [the technical architecture](../mini-agent-factory-architecture.md). Key decisions:

| Decision | Choice | Reason |
|---|---|---|
| Language | Python, no runtime dependencies | Small, readable, testable anywhere |
| Models | Microsoft Foundry via the OpenAI-compatible v1 endpoint, Entra ID auth | Keyless, enterprise-ready, model choice per deployment |
| Offline mode | Deterministic mock outputs per agent | CI, demos and control testing without cost |
| Gate | A persisted run state that stops at `approval`; resume on approve | Approval can happen hours later, from CLI or MCP |
| Audit | Hash-chained JSONL | Tamper-evident without extra infrastructure |
| Isolation | One vault per client with a path guard | Isolation by construction |

## Results

| Check | Result |
|---|---|
| Automated tests | **11 passed** (gate, approval/rejection, release blocking, isolation, leak detection, provider policy, budget, audit tamper detection, coverage, prefixes) |
| End-to-end offline run (T-1001) | 5 stages → gate → approved → documentation → release with manifest; audit verified |
| Artifacts per run | 8 files (+ manifest), see [examples/T-1001-contoso](../../code/mini-agent-factory/examples/T-1001-contoso/) |
| Cost tracking | Per stage and per run (mock run priced with example rates) |

## Limitations
- Mock runs prove **flow and controls**, not output quality. The next step is to evaluate Foundry runs on 10 real tickets with reviewer scoring (first-pass approval rate, rework time).
- Sequential stages only; there is no parallel work yet.
- Folder-level isolation. Production needs per-client storage and identities (see the runbook).

## Decision
**Adopt** as the reference implementation for the factory's control plane; next, evaluate output quality with Foundry models.

*Engineer Verduga*
