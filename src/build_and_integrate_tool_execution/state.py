"""Small in-memory state store enforcing replay and call-count invariants."""
from dataclasses import dataclass, field
from threading import Lock


@dataclass
class ExecutionState:
    max_calls: int
    seen_keys: set[str] = field(default_factory=set)
    call_count: int = 0
    _lock: Lock = field(default_factory=Lock, repr=False)

    def reserve(self, idempotency_key: str) -> str | None:
        with self._lock:
            if idempotency_key in self.seen_keys:
                return "duplicate_request"
            if self.call_count >= self.max_calls:
                return "call_budget_exceeded"
            self.seen_keys.add(idempotency_key)
            self.call_count += 1
            return None
