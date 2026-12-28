"""Redacted, structured trace creation; raw arguments are never recorded."""
from __future__ import annotations
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha256
from typing import Any
import json


def make_evidence_id(correlation_id: str, status: str, payload: Any) -> str:
    canonical = json.dumps(
        {"correlation_id": correlation_id, "status": status, "payload": payload},
        sort_keys=True, default=str,
    )
    return "ev-" + sha256(canonical.encode()).hexdigest()[:12]


def trace_record(result: Any, tool_name: str, owner: str) -> dict[str, Any]:
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "correlation_id": result.correlation_id,
        "tool_name": tool_name,
        "owner": owner,
        "status": result.status.value,
        "error_code": result.error_code,
        "evidence_id": result.evidence_id,
        "elapsed_ms": result.elapsed_ms,
        "result_count": result.result_count,
        "provenance": dict(result.provenance),
        "redaction": "request arguments and user-provided query omitted",
    }
