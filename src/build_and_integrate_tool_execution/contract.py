"""Typed contracts for requests and verified execution outcomes."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping
import re


class ToolStatus(str, Enum):
    COMPLETED = "completed"
    BLOCKED = "blocked"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    UNRESOLVED = "unresolved"


@dataclass(frozen=True)
class ExecutionRequest:
    correlation_id: str
    tool_name: str
    arguments: Mapping[str, Any]
    requested_by: str
    scope: str
    idempotency_key: str
    created_at: int
    expires_at: int

    def validate(self) -> None:
        for name, value in (
            ("correlation_id", self.correlation_id),
            ("tool_name", self.tool_name),
            ("requested_by", self.requested_by),
            ("scope", self.scope),
            ("idempotency_key", self.idempotency_key),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if not re.fullmatch(r"[A-Za-z0-9_-]{8,80}", self.correlation_id):
            raise ValueError("correlation_id format is invalid")
        if not isinstance(self.arguments, Mapping):
            raise ValueError("arguments must be a mapping")
        if not isinstance(self.created_at, int) or not isinstance(self.expires_at, int):
            raise ValueError("timestamps must be integers")
        if self.expires_at <= self.created_at:
            raise ValueError("request expiry must be after creation")


@dataclass(frozen=True)
class SearchHit:
    title: str
    url: str
    snippet: str


@dataclass(frozen=True)
class ExecutionResult:
    correlation_id: str
    status: ToolStatus
    data: Mapping[str, Any] | None = None
    error_code: str = ""
    error: str = ""
    evidence_id: str = ""
    elapsed_ms: int = 0
    result_count: int = 0
    provenance: Mapping[str, str] = field(default_factory=dict)

    @property
    def verified(self) -> bool:
        return self.status is ToolStatus.COMPLETED and self.evidence_id != ""
