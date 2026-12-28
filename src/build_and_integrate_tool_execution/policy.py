"""Application-enforced authorization and resource budgets."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ExecutionPolicy:
    allowed_tools: frozenset[str] = frozenset({"search"})
    allowed_roles: frozenset[str] = frozenset({"researcher", "operator"})
    allowed_scopes: frozenset[str] = frozenset({"public_research"})
    max_calls: int = 5
    max_results: int = 5
    max_query_chars: int = 200
    max_output_chars: int = 2_000
    timeout_seconds: float = 1.0
    max_cost_units: int = 1

    def __post_init__(self) -> None:
        if min(self.max_calls, self.max_results, self.max_query_chars,
               self.max_output_chars, self.max_cost_units) <= 0:
            raise ValueError("policy limits must be positive")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
