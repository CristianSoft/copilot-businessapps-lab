"""
Tamper-evident audit trail.

Each event is one JSON line that includes the SHA-256 hash of the previous event. Editing or deleting
any past line breaks the chain, and `verify()` reports exactly where.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from factory.models import utc_now

GENESIS = "0" * 64


def _digest(entry: dict[str, Any]) -> str:
    canonical = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class AuditTrail:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _last_hash(self) -> str:
        if not self.path.exists():
            return GENESIS
        last = ""
        with self.path.open("r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    last = line
        return json.loads(last)["hash"] if last else GENESIS

    def record(self, event: str, actor: str, **data: Any) -> dict[str, Any]:
        entry = {"ts": utc_now(), "event": event, "actor": actor, "data": data, "prev": self._last_hash()}
        entry["hash"] = _digest({k: v for k, v in entry.items() if k != "hash"})
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")
        return entry

    def events(self, run_id: str | None = None) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows = [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]
        return [r for r in rows if run_id is None or r["data"].get("run_id") == run_id]

    def verify(self) -> tuple[bool, str]:
        prev = GENESIS
        for number, row in enumerate(self.events(), start=1):
            expected = _digest({k: v for k, v in row.items() if k != "hash"})
            if row["prev"] != prev:
                return False, f"line {number}: chain broken (prev hash mismatch)"
            if row["hash"] != expected:
                return False, f"line {number}: content was modified"
            prev = row["hash"]
        return True, "audit trail intact"
