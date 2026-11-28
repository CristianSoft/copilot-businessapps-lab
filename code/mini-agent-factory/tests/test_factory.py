"""
End-to-end tests of the factory using the offline MockLLM.
Author: Engineer Verduga
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from factory.audit import AuditTrail
from factory.llm import LLMResponse, MockLLM
from factory.management import BudgetExceeded
from factory.models import RunStatus, Ticket
from factory.orchestrator import ApprovalRequired, Orchestrator, RELEASE
from factory.vault import ClientVault, IsolationError

PROJECT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    shutil.copytree(PROJECT / "clients", tmp_path / "clients")
    return tmp_path


@pytest.fixture()
def ticket() -> Ticket:
    return Ticket.from_markdown(PROJECT / "tickets" / "T-1001-warranty-claims.md")


def test_ticket_parsing(ticket: Ticket) -> None:
    assert ticket.id == "T-1001"
    assert ticket.type == "feature"
    assert "Warranty Claim" in ticket.body


def test_run_stops_at_approval_gate(root: Path, ticket: Ticket) -> None:
    state = Orchestrator(root, MockLLM()).submit("contoso", ticket)
    assert state.status == RunStatus.AWAITING_APPROVAL
    assert [r.stage for r in state.results] == ["requirements", "architecture", "development", "qa", "compliance"]
    # nothing has been released yet
    assert not (root / "workspaces" / "contoso" / "deliverables").exists()


def test_approve_resumes_and_releases(root: Path, ticket: Ticket) -> None:
    orchestrator = Orchestrator(root, MockLLM())
    state = orchestrator.submit("contoso", ticket)
    state = orchestrator.approve("contoso", state.run_id, "Engineer Verduga", "Reviewed design and tests")

    assert state.status == RunStatus.RELEASED
    assert state.approved_by == "Engineer Verduga"
    out = root / "workspaces" / "contoso" / "deliverables" / state.run_id
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    names = {f["path"] for f in manifest["files"]}
    assert {"01-requirements.md", "02-architecture.md", "04-test-plan.md", "06-release-notes.md"} <= names
    assert any(n.endswith("ValidationPlugin.cs") for n in names)


def test_reject_records_lesson(root: Path, ticket: Ticket) -> None:
    orchestrator = Orchestrator(root, MockLLM())
    state = orchestrator.submit("contoso", ticket)
    state = orchestrator.reject("contoso", state.run_id, "Engineer Verduga", "Reuse the standard case table")
    assert state.status == RunStatus.REJECTED
    lessons = ClientVault(root, "contoso").lessons()
    assert "Reuse the standard case table" in lessons[-1]["lesson"]


def test_release_without_approval_is_impossible(root: Path, ticket: Ticket) -> None:
    orchestrator = Orchestrator(root, MockLLM())
    state = orchestrator.submit("contoso", ticket)
    state.current_stage = state.plan.index(RELEASE)  # try to jump past the gate
    vault = ClientVault(root, "contoso")
    with pytest.raises(ApprovalRequired):
        orchestrator._release(vault, state, AuditTrail(vault.path("audit", "audit.jsonl")))


def test_every_story_has_tests_and_artifacts_use_client_prefix(root: Path, ticket: Ticket) -> None:
    state = Orchestrator(root, MockLLM()).submit("contoso", ticket, auto_approve=True)
    assert state.status == RunStatus.RELEASED
    assert not any("has no test case" in f for f in state.auditor_findings)
    tables = json.loads((root / "workspaces" / "contoso" / "runs" / state.run_id / "artifacts" / "03-solution" / "tables.json").read_text())
    assert all(t["schema_name"].startswith("ctso_") for t in tables)


def test_client_isolation(root: Path) -> None:
    vault = ClientVault(root, "contoso")
    with pytest.raises(IsolationError):
        vault.read_text("../fabrikam/runs/anything.json")
    with pytest.raises(IsolationError):
        ClientVault(root, "../fabrikam")


def test_cross_client_leak_is_flagged(root: Path, ticket: Ticket) -> None:
    leaky = Ticket(id="T-9", title="Copy the Fabrikam KYC design", type="feature",
                   body="Entities: Fabrikam Review\n- Reuse what we built for fabrikam")
    state = Orchestrator(root, MockLLM()).submit("contoso", leaky)
    assert any("prohibited term 'fabrikam'" in f for f in state.auditor_findings)


def test_provider_policy_per_client(root: Path, ticket: Ticket) -> None:
    class FakeFoundry(MockLLM):
        name = "foundry"

    with pytest.raises(PermissionError):
        Orchestrator(root, FakeFoundry()).submit("fabrikam", ticket)


def test_budget_is_enforced(root: Path, ticket: Ticket) -> None:
    class ExpensiveLLM(MockLLM):
        def complete(self, system, user, *, mock, json_mode=False):
            text = mock()
            return LLMResponse(text=text, model="gpt-4.1", input_tokens=200_000, output_tokens=200_000)

    with pytest.raises(BudgetExceeded):
        Orchestrator(root, ExpensiveLLM()).submit("fabrikam", ticket)
    run = ClientVault(root, "fabrikam").list_runs()[-1]
    assert run.status == RunStatus.FAILED


def test_audit_trail_is_tamper_evident(root: Path, ticket: Ticket) -> None:
    Orchestrator(root, MockLLM()).submit("contoso", ticket, auto_approve=True)
    trail = AuditTrail(root / "workspaces" / "contoso" / "audit" / "audit.jsonl")
    assert trail.verify()[0] is True

    lines = trail.path.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[2])
    tampered["actor"] = "someone-else"
    lines[2] = json.dumps(tampered, sort_keys=True)
    trail.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ok, message = trail.verify()
    assert not ok and "line 3" in message
