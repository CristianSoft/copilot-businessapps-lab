"""
Orchestrator: plans the work, routes it through the production line, stops at the human approval
gate, and resumes after an engineer approves. Nothing reaches the release stage unapproved.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from factory.agents import WORKERS, WorkContext
from factory.audit import AuditTrail
from factory.llm import LLMProvider
from factory.management import AuditorAgent, EconomicsAgent
from factory.models import Artifact, RunState, RunStatus, StageResult, Ticket, utc_now
from factory.vault import ClientVault

APPROVAL = "approval"
RELEASE = "release"
PLAN = ["requirements", "architecture", "development", "qa", "compliance", APPROVAL, "documentation", RELEASE]


class ApprovalRequired(Exception):
    """Raised when someone tries to release without an approved gate."""


class Orchestrator:
    name = "orchestrator"

    def __init__(self, root: Path, llm: LLMProvider) -> None:
        self.root = root
        self.llm = llm

    # ───────────────────────── public API ─────────────────────────
    def submit(self, client_id: str, ticket: Ticket, auto_approve: bool = False) -> RunState:
        vault = self._vault(client_id)
        if self.llm.name not in vault.config.allowed_providers:
            raise PermissionError(f"Provider '{self.llm.name}' is not allowed for client '{client_id}'.")

        state = RunState(run_id=RunState.new_id(), client_id=client_id, ticket=ticket, plan=list(PLAN))
        audit = self._audit(vault)
        audit.record("run_started", self.name, run_id=state.run_id, ticket=ticket.id, plan=state.plan,
                     provider=self.llm.name)
        state.status = RunStatus.IN_PROGRESS
        vault.save_run(state)
        return self._advance(vault, state, auto_approve)

    def approve(self, client_id: str, run_id: str, approver: str, note: str = "") -> RunState:
        vault = self._vault(client_id)
        state = vault.load_run(run_id)
        if state.status != RunStatus.AWAITING_APPROVAL:
            raise ValueError(f"Run {run_id} is '{state.status.value}', not awaiting approval.")
        self._decide(vault, state, approved=True, approver=approver, note=note)
        return self._advance(vault, state, auto_approve=False)

    def reject(self, client_id: str, run_id: str, approver: str, note: str) -> RunState:
        vault = self._vault(client_id)
        state = vault.load_run(run_id)
        if state.status != RunStatus.AWAITING_APPROVAL:
            raise ValueError(f"Run {run_id} is '{state.status.value}', not awaiting approval.")
        self._decide(vault, state, approved=False, approver=approver, note=note)
        vault.remember({"run_id": run_id, "ticket": state.ticket.id, "lesson": f"Rejected by {approver}: {note}"})
        return state

    # ───────────────────────── internals ─────────────────────────
    def _vault(self, client_id: str) -> ClientVault:
        return ClientVault(self.root, client_id)

    @staticmethod
    def _audit(vault: ClientVault) -> AuditTrail:
        return AuditTrail(vault.path("audit", "audit.jsonl"))

    def _advance(self, vault: ClientVault, state: RunState, auto_approve: bool) -> RunState:
        audit = self._audit(vault)
        economics = EconomicsAgent(budget_usd=vault.config.budget_usd, spent_usd=state.total_cost)
        auditor = AuditorAgent(vault.config.prohibited_terms)
        ctx = WorkContext(ticket=state.ticket, client=vault.config, artifacts=self._load_artifacts(vault, state),
                          lessons=vault.lessons())

        try:
            while state.current_stage < len(state.plan):
                stage = state.plan[state.current_stage]

                if stage == APPROVAL:
                    if state.status != RunStatus.APPROVED:
                        state.auditor_findings = sorted(set(
                            state.auditor_findings + auditor.coverage(ctx.get("requirements"), ctx.get("tests"))))
                        audit.record("approval_requested", self.name, run_id=state.run_id,
                                     findings=state.auditor_findings, cost_usd=state.total_cost)
                        if auto_approve:
                            self._decide(vault, state, approved=True, approver="auto-approve (test mode)", note="")
                        else:
                            state.status = RunStatus.AWAITING_APPROVAL
                            break
                    state.current_stage += 1
                    continue

                if stage == RELEASE:
                    self._release(vault, state, audit)
                    state.current_stage += 1
                    continue

                worker = WORKERS[stage]
                audit.record("stage_started", worker.name, run_id=state.run_id, stage=stage)
                artifacts, response = worker.run(ctx, self.llm)
                cost = economics.charge(response.model, response.input_tokens, response.output_tokens)

                findings: list[str] = []
                for artifact in artifacts:
                    vault.write_text(f"runs/{state.run_id}/artifacts/{artifact.name}", artifact.content)
                    # The structured artifact of a stage (the one with data) is the one later stages read.
                    if artifact.data is not None or artifact.kind not in ctx.artifacts:
                        ctx.artifacts[artifact.kind] = artifact
                    findings += auditor.review(artifact)
                    audit.record("artifact_written", worker.name, run_id=state.run_id, name=artifact.name,
                                 sha256=hashlib.sha256(artifact.content.encode()).hexdigest())
                self._save_artifacts(vault, state, artifacts)

                state.results.append(StageResult(stage=stage, agent=worker.name, artifacts=[a.name for a in artifacts],
                                                 input_tokens=response.input_tokens, output_tokens=response.output_tokens,
                                                 cost_usd=cost, findings=findings))
                state.auditor_findings = sorted(set(state.auditor_findings + findings))
                audit.record("stage_completed", worker.name, run_id=state.run_id, stage=stage, model=response.model,
                             input_tokens=response.input_tokens, output_tokens=response.output_tokens, cost_usd=cost,
                             findings=findings)
                state.current_stage += 1
                state.updated_at = utc_now()
                vault.save_run(state)

            if economics.utilisation > 0.8:
                audit.record("budget_warning", "economics-agent", run_id=state.run_id,
                             utilisation=round(economics.utilisation, 3))
        except Exception as exc:
            state.status = RunStatus.FAILED
            audit.record("run_failed", self.name, run_id=state.run_id, error=str(exc))
            vault.save_run(state)
            raise

        state.updated_at = utc_now()
        vault.save_run(state)
        return state

    def _decide(self, vault: ClientVault, state: RunState, approved: bool, approver: str, note: str) -> None:
        state.status = RunStatus.APPROVED if approved else RunStatus.REJECTED
        state.approved_by = approver
        state.decision_note = note
        self._audit(vault).record("approval_decision", approver, run_id=state.run_id,
                                  decision="approved" if approved else "rejected", note=note,
                                  open_findings=state.auditor_findings)
        vault.save_run(state)

    def _release(self, vault: ClientVault, state: RunState, audit: AuditTrail) -> None:
        if state.status != RunStatus.APPROVED or not state.approved_by:
            raise ApprovalRequired("Release blocked: the run has not been approved by an engineer.")
        source = vault.path("runs", state.run_id, "artifacts")
        files = sorted(p for p in source.rglob("*") if p.is_file())
        manifest = {
            "run_id": state.run_id, "client": state.client_id, "ticket": state.ticket.id,
            "approved_by": state.approved_by, "released_at": utc_now(), "cost_usd": state.total_cost,
            "files": [{"path": p.relative_to(source).as_posix(),
                       "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],
        }
        for p in files:
            vault.write_text(f"deliverables/{state.run_id}/{p.relative_to(source).as_posix()}", p.read_text(encoding="utf-8"))
        vault.write_text(f"deliverables/{state.run_id}/manifest.json", json.dumps(manifest, indent=2))
        state.status = RunStatus.RELEASED
        audit.record("released", self.name, run_id=state.run_id, files=len(files), approved_by=state.approved_by)
        vault.remember({"run_id": state.run_id, "ticket": state.ticket.id,
                        "lesson": f"Released with {len(state.auditor_findings)} auditor findings accepted by {state.approved_by}."})

    @staticmethod
    def _save_artifacts(vault: ClientVault, state: RunState, artifacts: list[Artifact]) -> None:
        index_rel = f"runs/{state.run_id}/artifacts.index.json"
        index_path = vault.path(*Path(index_rel).parts)
        index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else []
        index += [asdict(a) for a in artifacts]
        vault.write_text(index_rel, json.dumps(index, indent=2))

    @staticmethod
    def _load_artifacts(vault: ClientVault, state: RunState) -> dict[str, Artifact]:
        index_path = vault.path("runs", state.run_id, "artifacts.index.json")
        if not index_path.exists():
            return {}
        result: dict[str, Artifact] = {}
        for raw in json.loads(index_path.read_text(encoding="utf-8")):
            artifact = Artifact(**raw)
            if artifact.kind not in result or artifact.data is not None:
                result[artifact.kind] = artifact
        return result
