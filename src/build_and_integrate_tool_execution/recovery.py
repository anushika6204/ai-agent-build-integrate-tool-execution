"""Explicit recovery guidance for terminal execution outcomes."""
from .contract import ToolStatus


RECOVERY = {
    ToolStatus.COMPLETED: "Use the bounded result; retain its evidence ID.",
    ToolStatus.BLOCKED: "Do not retry unchanged. Correct authorization, scope, or request.",
    ToolStatus.TIMED_OUT: "Treat outcome as unknown; do not convert it to empty success. Retry only with a new approved request and idempotency key.",
    ToolStatus.FAILED: "Inspect the error code, fix the adapter/configuration, then submit a new request.",
    ToolStatus.UNRESOLVED: "Quarantine the result and request independent verification.",
}


def recovery_action(status: ToolStatus) -> str:
    return RECOVERY[status]
