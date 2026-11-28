"""
Management floor: agents that make the factory better and safer, rather than doing client work.

- EconomicsAgent tracks model spend per run against each client's budget.
- AuditorAgent reviews every stage's output with deterministic checks and flags risks before the gate.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from factory.models import Artifact

# Example prices per 1,000 tokens (input, output) in USD. Set them to your own agreement and model choice.
PRICING_PER_1K: dict[str, tuple[float, float]] = {
    "mock-model": (0.0004, 0.0016),
    "gpt-4.1-mini": (0.0004, 0.0016),
    "gpt-4.1": (0.002, 0.008),
}


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class EconomicsAgent:
    budget_usd: float
    spent_usd: float = 0.0

    def cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        price_in, price_out = PRICING_PER_1K.get(model, PRICING_PER_1K["gpt-4.1"])
        return round(input_tokens / 1000 * price_in + output_tokens / 1000 * price_out, 6)

    def charge(self, model: str, input_tokens: int, output_tokens: int) -> float:
        amount = self.cost(model, input_tokens, output_tokens)
        if self.spent_usd + amount > self.budget_usd:
            raise BudgetExceeded(
                f"Run would exceed the client budget (${self.budget_usd:.2f}); spent ${self.spent_usd:.4f}."
            )
        self.spent_usd = round(self.spent_usd + amount, 6)
        return amount

    @property
    def utilisation(self) -> float:
        return self.spent_usd / self.budget_usd if self.budget_usd else 1.0


_SECRET_PATTERNS = [
    re.compile(r"(?i)(client_secret|password|apikey|api_key)\s*[:=]\s*['\"][^'\"]{6,}['\"]"),
    re.compile(r"AccountKey=[A-Za-z0-9+/=]{20,}"),
]


class AuditorAgent:
    """Reviews every artifact. Findings are shown to the engineer at the approval gate."""

    name = "auditor"

    def __init__(self, prohibited_terms: list[str]) -> None:
        self.prohibited_terms = [t.lower() for t in prohibited_terms]

    def review(self, artifact: Artifact) -> list[str]:
        findings: list[str] = []
        text = artifact.content

        if len(text.strip()) < 40:
            findings.append(f"[{artifact.name}] output is suspiciously short")

        for pattern in _SECRET_PATTERNS:
            if pattern.search(text):
                findings.append(f"[{artifact.name}] possible secret or credential in output")

        lowered = text.lower()
        for term in self.prohibited_terms:
            if term and term in lowered:
                findings.append(f"[{artifact.name}] contains prohibited term '{term}' (possible cross-client leak)")

        if artifact.kind == "requirements" and artifact.data is not None:
            for story in artifact.data.get("stories", []):
                if not story.get("acceptance_criteria"):
                    findings.append(f"[{artifact.name}] story {story.get('id')} has no acceptance criteria")

        if artifact.kind == "compliance" and artifact.data is not None:
            for item in artifact.data.get("findings", []):
                if item.get("severity") == "high":
                    findings.append(f"[{artifact.name}] HIGH compliance finding: {item.get('title')}")

        return findings

    @staticmethod
    def coverage(requirements: Artifact | None, tests: Artifact | None) -> list[str]:
        """Every story must be covered by at least one test case."""
        if not requirements or not tests or requirements.data is None or tests.data is None:
            return []
        story_ids = {s["id"] for s in requirements.data.get("stories", [])}
        covered = {c.get("story_id") for c in tests.data.get("test_cases", [])}
        return [f"[tests] story {sid} has no test case" for sid in sorted(story_ids - covered)]
