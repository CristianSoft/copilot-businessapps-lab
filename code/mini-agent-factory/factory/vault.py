"""
Client vault: one isolated workspace per client.

Every read and write goes through ClientVault, which refuses any path that resolves outside the
client's own folder. Workers only ever receive a vault for the client of the current run, so client
data cannot mix, by construction.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from factory.models import RunState

_SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")


class IsolationError(PermissionError):
    """Raised when code tries to touch data outside the current client's vault."""


@dataclass
class ClientConfig:
    client_id: str
    name: str
    budget_usd: float = 5.0
    allowed_providers: list[str] = field(default_factory=lambda: ["mock"])
    standards: list[str] = field(default_factory=list)          # client engineering standards for workers
    prohibited_terms: list[str] = field(default_factory=list)   # e.g. other clients' names, secrets markers
    publisher_prefix: str = "ctso"


class ClientVault:
    def __init__(self, root: Path, client_id: str) -> None:
        if not _SAFE_ID.match(client_id):
            raise IsolationError(f"Invalid client id '{client_id}'.")
        self.client_id = client_id
        self.root = root.resolve()
        self.base = (self.root / "workspaces" / client_id).resolve()
        self.base.mkdir(parents=True, exist_ok=True)
        self.config = self._load_config()

    # ---------- configuration ----------
    def _load_config(self) -> ClientConfig:
        cfg_path = self.root / "clients" / self.client_id / "client.json"
        if not cfg_path.exists():
            raise FileNotFoundError(f"Client '{self.client_id}' is not onboarded (missing {cfg_path}).")
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        return ClientConfig(client_id=self.client_id, **{k: v for k, v in data.items() if k != "client_id"})

    # ---------- guarded file access ----------
    def path(self, *parts: str) -> Path:
        candidate = self.base.joinpath(*parts).resolve()
        if candidate != self.base and self.base not in candidate.parents:
            raise IsolationError(f"Access outside the vault of '{self.client_id}' is not allowed: {candidate}")
        return candidate

    def write_text(self, relative: str, content: str) -> Path:
        target = self.path(*Path(relative).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target

    def read_text(self, relative: str) -> str:
        return self.path(*Path(relative).parts).read_text(encoding="utf-8")

    # ---------- run state ----------
    def save_run(self, state: RunState) -> None:
        self.write_text(f"runs/{state.run_id}/state.json", json.dumps(state.to_dict(), indent=2))

    def load_run(self, run_id: str) -> RunState:
        return RunState.from_dict(json.loads(self.read_text(f"runs/{run_id}/state.json")))

    def list_runs(self) -> list[RunState]:
        runs_dir = self.path("runs")
        if not runs_dir.exists():
            return []
        states = [RunState.from_dict(json.loads(p.read_text(encoding="utf-8"))) for p in runs_dir.glob("*/state.json")]
        return sorted(states, key=lambda s: s.created_at)

    # ---------- knowledge & memory ----------
    def remember(self, lesson: dict[str, Any]) -> None:
        """Append a lesson learned (per client) that future runs can use as context."""
        path = self.path("memory", "lessons.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(lesson) + "\n")

    def lessons(self, limit: int = 5) -> list[dict[str, Any]]:
        path = self.path("memory", "lessons.jsonl")
        if not path.exists():
            return []
        lines = path.read_text(encoding="utf-8").splitlines()
        return [json.loads(l) for l in lines[-limit:]]
