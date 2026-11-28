"""
Command line: the engineer's workspace for the factory.

    python -m factory run      --client contoso --ticket tickets/T-1001-warranty-claims.md
    python -m factory status   --client contoso
    python -m factory approve  --client contoso --run <run-id> --by "Engineer Verduga" --note "Reviewed"
    python -m factory reject   --client contoso --run <run-id> --by "Engineer Verduga" --note "Use existing table"
    python -m factory audit    --client contoso [--run <run-id>] [--verify]
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

from factory.audit import AuditTrail
from factory.llm import get_provider
from factory.models import RunState, RunStatus, Ticket
from factory.orchestrator import Orchestrator
from factory.vault import ClientVault

ROOT = Path(os.environ.get("FACTORY_ROOT", Path(__file__).resolve().parent.parent))


def _print_run(state: RunState) -> None:
    print(f"\nRun {state.run_id} · client {state.client_id} · ticket {state.ticket.id}")
    print(f"Status: {state.status.value.upper()}   Cost: ${state.total_cost:.4f}")
    for r in state.results:
        flag = f"  ⚠ {len(r.findings)} finding(s)" if r.findings else ""
        print(f"  ✓ {r.stage:<14} {r.agent:<20} {r.input_tokens:>6} in / {r.output_tokens:>6} out  ${r.cost_usd:.4f}{flag}")
    if state.status == RunStatus.AWAITING_APPROVAL:
        print("\n  ⏸  Waiting at the approval gate. Auditor findings:")
        for f in state.auditor_findings or ["(none)"]:
            print(f"     - {f}")
        print(f"\n  Approve:  python -m factory approve --client {state.client_id} --run {state.run_id} --by \"<name>\"")
    if state.status == RunStatus.RELEASED:
        print(f"\n  Deliverables: workspaces/{state.client_id}/deliverables/{state.run_id}/ (approved by {state.approved_by})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="factory", description="Mini Agent Factory · Engineer Verduga")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Assign a ticket to the factory")
    run.add_argument("--client", required=True)
    run.add_argument("--ticket", required=True, type=Path)
    run.add_argument("--provider", default=os.environ.get("FACTORY_PROVIDER", "mock"), choices=["mock", "foundry"])
    run.add_argument("--auto-approve", action="store_true", help="Demo/test only: skip the human gate")

    status = sub.add_parser("status", help="List runs for a client")
    status.add_argument("--client", required=True)

    for name in ("approve", "reject"):
        p = sub.add_parser(name, help=f"{name.capitalize()} a run waiting at the gate")
        p.add_argument("--client", required=True)
        p.add_argument("--run", required=True)
        p.add_argument("--by", required=True, help="Name of the approving engineer")
        p.add_argument("--note", default="")
        p.add_argument("--provider", default=os.environ.get("FACTORY_PROVIDER", "mock"), choices=["mock", "foundry"])

    audit = sub.add_parser("audit", help="Show or verify the audit trail")
    audit.add_argument("--client", required=True)
    audit.add_argument("--run")
    audit.add_argument("--verify", action="store_true")

    args = parser.parse_args(argv)

    if args.command == "run":
        orchestrator = Orchestrator(ROOT, get_provider(args.provider))
        state = orchestrator.submit(args.client, Ticket.from_markdown(args.ticket), auto_approve=args.auto_approve)
        _print_run(state)
        return 0

    if args.command in ("approve", "reject"):
        orchestrator = Orchestrator(ROOT, get_provider(args.provider))
        if args.command == "approve":
            state = orchestrator.approve(args.client, args.run, args.by, args.note)
        else:
            state = orchestrator.reject(args.client, args.run, args.by, args.note or "No reason given")
        _print_run(state)
        return 0

    vault = ClientVault(ROOT, args.client)
    if args.command == "status":
        for s in vault.list_runs():
            print(f"{s.run_id}  {s.status.value:<18} {s.ticket.id:<8} ${s.total_cost:.4f}  {s.ticket.title}")
        return 0

    trail = AuditTrail(vault.path("audit", "audit.jsonl"))
    if args.verify:
        ok, message = trail.verify()
        print(("✓ " if ok else "✗ ") + message)
        return 0 if ok else 1
    for e in trail.events(args.run):
        print(f"{e['ts']}  {e['event']:<20} {e['actor']:<22} {e['data'].get('stage', e['data'].get('name', ''))}")
    return 0
