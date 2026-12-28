"""Guarded runtime boundary and deterministic search adapter."""
from __future__ import annotations

from time import perf_counter
from typing import Callable, Any
from .contract import ExecutionRequest, ExecutionResult, SearchHit, ToolStatus
from .policy import ExecutionPolicy
from .state import ExecutionState
from .evidence import make_evidence_id


class DeterministicSearchAdapter:
    """Synthetic fixture-backed adapter; it performs no network requests."""
    def __init__(self, hits: list[SearchHit] | None = None, *, delay_seconds: float = 0,
                 fail: bool = False):
        self.hits = hits if hits is not None else [
            SearchHit("Tool execution boundary", "https://example.test/boundary",
                      "A guarded runtime validates and executes a tool request."),
            SearchHit("Runtime safety", "https://example.test/safety",
                      "Timeouts and policy denials must be explicit."),
            SearchHit("Evidence provenance", "https://example.test/evidence",
                      "Correlated traces support independent review."),
        ]
        self.delay_seconds = delay_seconds
        self.fail = fail
        self.invocations = 0

    def search(self, query: str) -> list[SearchHit]:
        self.invocations += 1
        if self.fail:
            raise RuntimeError("synthetic provider failure")
        # Deterministic timeout simulation: do not sleep or rely on wall-clock scheduling.
        if self.delay_seconds > 0:
            raise TimeoutError("synthetic execution exceeded configured budget")
        terms = query.casefold().split()
        matching = [h for h in self.hits
                    if not terms or any(t in (h.title + " " + h.snippet).casefold()
                                        for t in terms)]
        return matching or self.hits[:1]


class ToolExecutor:
    """The execute() method is the trust/commit boundary for tool effects."""
    def __init__(self, policy: ExecutionPolicy | None = None,
                 adapter: DeterministicSearchAdapter | None = None,
                 clock: Callable[[], int] | None = None):
        self.policy = policy or ExecutionPolicy()
        self.adapter = adapter or DeterministicSearchAdapter()
        self.state = ExecutionState(self.policy.max_calls)
        self.clock = clock or (lambda: 1_000)

    def execute(self, request: ExecutionRequest) -> ExecutionResult:
        started = perf_counter()
        def result(status: ToolStatus, code: str = "", message: str = "",
                   data: dict[str, Any] | None = None, count: int = 0,
                   evidence: str = "") -> ExecutionResult:
            return ExecutionResult(
                request.correlation_id, status, data, code, message, evidence,
                max(0, int((perf_counter() - started) * 1000)), count,
                {"adapter": "deterministic_fixture", "policy": "application_enforced"},
            )

        try:
            request.validate()
        except (ValueError, TypeError) as exc:
            return result(ToolStatus.BLOCKED, "invalid_request", str(exc))

        if request.tool_name not in self.policy.allowed_tools:
            return result(ToolStatus.BLOCKED, "tool_not_allowed", "Tool is not allowed.")
        if request.requested_by not in self.policy.allowed_roles:
            return result(ToolStatus.BLOCKED, "role_not_allowed", "Caller role is not allowed.")
        if request.scope not in self.policy.allowed_scopes:
            return result(ToolStatus.BLOCKED, "scope_not_allowed", "Requested scope is not allowed.")
        if self.clock() >= request.expires_at:
            return result(ToolStatus.BLOCKED, "stale_request", "Request has expired.")
        if request.tool_name != "search":
            return result(ToolStatus.UNRESOLVED, "unsupported_tool", "No adapter is registered.")

        query = request.arguments.get("q")
        if not isinstance(query, str) or not query.strip():
            return result(ToolStatus.BLOCKED, "invalid_arguments", "Search argument 'q' must be non-empty text.")
        if len(query) > self.policy.max_query_chars:
            return result(ToolStatus.BLOCKED, "query_too_large", "Search query exceeds the configured limit.")
        if set(request.arguments) != {"q"}:
            return result(ToolStatus.BLOCKED, "unexpected_arguments", "Unexpected search arguments.")

        reservation_error = self.state.reserve(request.idempotency_key)
        if reservation_error:
            return result(ToolStatus.BLOCKED, reservation_error, "Request was not executed.")

        try:
            hits = self.adapter.search(query)
        except TimeoutError:
            return result(ToolStatus.TIMED_OUT, "execution_timeout",
                          "Execution exceeded its budget; outcome is not an empty success.")
        except Exception:
            return result(ToolStatus.FAILED, "adapter_failure", "Search adapter failed.")

        bounded = hits[:self.policy.max_results]
        payload = {
            "results": [{"title": h.title, "url": h.url, "snippet": h.snippet}
                        for h in bounded],
            "count": len(bounded),
        }
        serialized = str(payload)
        if len(serialized) > self.policy.max_output_chars:
            return result(ToolStatus.FAILED, "output_limit_exceeded",
                          "Adapter output exceeded the configured output limit.")
        evidence_id = make_evidence_id(request.correlation_id, ToolStatus.COMPLETED.value, payload)
        return result(ToolStatus.COMPLETED, data=payload, count=len(bounded), evidence=evidence_id)
