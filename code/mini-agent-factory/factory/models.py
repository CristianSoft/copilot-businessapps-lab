"""Domain model of the factory: tickets, artifacts, runs and their states."""
from __future__ import annotations

import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class RunStatus(str, Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    RELEASED = "released"
    FAILED = "failed"


@dataclass
class Ticket:
    """A unit of work assigned to the factory (a user story, change request or bug)."""

    id: str
    title: str
    type: str  # feature | bug | change
    body: str
    priority: str = "medium"

    @classmethod
    def from_markdown(cls, path: Path) -> "Ticket":
        """Parse a ticket file with a small front-matter block (id, title, type, priority)."""
        text = path.read_text(encoding="utf-8")
        meta: dict[str, str] = {}
        body = text
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
        if match:
            for line in match.group(1).splitlines():
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip()] = value.strip().strip('"')
            body = match.group(2)
        return cls(
            id=meta.get("id", path.stem),
            title=meta.get("title", path.stem),
            type=meta.get("type", "feature"),
            priority=meta.get("priority", "medium"),
            body=body.strip(),
        )


@dataclass
class Artifact:
    """Something a worker produced: a document, a design, code, a test plan."""

    name: str  # file name inside the run folder, e.g. "02-architecture.md"
    kind: str  # requirements | architecture | code | tests | compliance | docs | release
    producer: str
    content: str
    data: dict[str, Any] | None = None  # structured payload when the worker returns JSON


@dataclass
class StageResult:
    stage: str
    agent: str
    artifacts: list[str]
    input_tokens: int
    output_tokens: int
    cost_usd: float
    findings: list[str] = field(default_factory=list)
    finished_at: str = field(default_factory=utc_now)


@dataclass
class RunState:
    """Persisted state of one run, so a run can stop at the approval gate and resume later."""

    run_id: str
    client_id: str
    ticket: Ticket
    plan: list[str]
    status: RunStatus = RunStatus.PLANNED
    current_stage: int = 0
    results: list[StageResult] = field(default_factory=list)
    auditor_findings: list[str] = field(default_factory=list)
    approved_by: str | None = None
    decision_note: str | None = None
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    @staticmethod
    def new_id() -> str:
        return f"run-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}"

    @property
    def total_cost(self) -> float:
        return round(sum(r.cost_usd for r in self.results), 6)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RunState":
        return cls(
            run_id=data["run_id"],
            client_id=data["client_id"],
            ticket=Ticket(**data["ticket"]),
            plan=data["plan"],
            status=RunStatus(data["status"]),
            current_stage=data["current_stage"],
            results=[StageResult(**r) for r in data["results"]],
            auditor_findings=data.get("auditor_findings", []),
            approved_by=data.get("approved_by"),
            decision_note=data.get("decision_note"),
            created_at=data["created_at"],
            updated_at=data["updated_at"],
        )
