"""
MCP server: lets Copilot Studio, Microsoft 365 Copilot (Cowork) or any MCP client drive the factory.

    pip install -e .[mcp]
    python -m factory.mcp_server            # Streamable HTTP on http://localhost:8765/mcp

Tools: submit_ticket · get_run · list_runs · approve_run. Approvals require a named engineer, so the human gate
is kept even when an agent is the caller.
"""
from __future__ import annotations

import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from factory.llm import get_provider
from factory.models import Ticket
from factory.orchestrator import Orchestrator
from factory.vault import ClientVault

ROOT = Path(os.environ.get("FACTORY_ROOT", Path(__file__).resolve().parent.parent))
PROVIDER = os.environ.get("FACTORY_PROVIDER", "mock")

mcp = FastMCP("mini-agent-factory", host="0.0.0.0", port=int(os.environ.get("PORT", "8765")))


def _summary(state) -> dict:
    return {
        "run_id": state.run_id,
        "status": state.status.value,
        "ticket": state.ticket.id,
        "stages_completed": [r.stage for r in state.results],
        "auditor_findings": state.auditor_findings,
        "cost_usd": state.total_cost,
        "approved_by": state.approved_by,
    }


@mcp.tool()
def submit_ticket(client_id: str, ticket_id: str, title: str, description: str, ticket_type: str = "feature") -> dict:
    """Assign a new Dynamics 365 / Power Platform ticket to the factory for a client. The run stops at the
    human approval gate; nothing is released without an engineer's approval."""
    ticket = Ticket(id=ticket_id, title=title, type=ticket_type, body=description)
    state = Orchestrator(ROOT, get_provider(PROVIDER)).submit(client_id, ticket)
    return _summary(state)


@mcp.tool()
def get_run(client_id: str, run_id: str) -> dict:
    """Get the status, completed stages, auditor findings and cost of a run."""
    return _summary(ClientVault(ROOT, client_id).load_run(run_id))


@mcp.tool()
def list_runs(client_id: str) -> list[dict]:
    """List the runs for a client, oldest first."""
    return [_summary(s) for s in ClientVault(ROOT, client_id).list_runs()]


@mcp.tool()
def approve_run(client_id: str, run_id: str, engineer_name: str, note: str = "") -> dict:
    """Approve a run waiting at the gate on behalf of a NAMED engineer, then release it. Only call this when the
    engineer has explicitly approved in the conversation."""
    if not engineer_name.strip():
        raise ValueError("An engineer's name is required to approve.")
    state = Orchestrator(ROOT, get_provider(PROVIDER)).approve(client_id, run_id, engineer_name, note)
    return _summary(state)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
