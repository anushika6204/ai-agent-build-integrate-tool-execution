# Build and Integrate Tool Execution

A focused Python 3.11+ implementation of tool execution as a guarded runtime boundary. It uses a deterministic, synthetic search adapter and makes no network calls or consequential changes.

## Scope

Implements the PDF's research-agent scenario: validate a selected search tool, enforce authorization/scope and bounded execution, capture a correlated result, and classify denial, timeout, and failure explicitly. It does not add live providers, credentials, a web UI, or unrelated agent features.

## Setup and exact commands

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
python -m pytest -q
python -m build
```

If the optional `build` command is unavailable, omit the final packaging command; it is not required to run the project.

Run the deterministic example:

```powershell
$env:PYTHONPATH = "src"
python examples/run_demo.py
```

Linux/macOS:

```bash
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[test]"
python -m pytest -q
PYTHONPATH=src python examples/run_demo.py
```

## Architecture and trust boundary

`ToolExecutor.execute()` in `src/build_and_integrate_tool_execution/core.py` is the trust/commit boundary. A request is only a proposal. The adapter output becomes a completed result only after validation, authorization, budget reservation, execution, output bounding, and evidence-ID creation.

Components:
- `contract.py`: immutable request/result models and terminal status enum.
- `policy.py`: role, tool, scope, and resource limits.
- `state.py`: idempotency and call-budget reservation.
- `core.py`: guarded execution and deterministic adapter.
- `evidence.py`: provenance IDs and redacted trace records.
- `recovery.py`: explicit safest-next-action guidance.

## Invariants

1. No adapter invocation occurs before request, role, tool, scope, expiry, and argument checks pass.
2. A duplicate idempotency key or exhausted call budget cannot execute.
3. A timeout is `timed_out`, never an empty successful result.
4. Only a completed result has an evidence ID and `verified=True`.
5. Returned result count never exceeds `max_results`.
6. Traces omit raw arguments and query text.

## Concept map and failure modes

`request -> contract validation -> policy/authorization -> state reservation -> adapter -> bounded result -> evidence -> terminal outcome`

Failure modes: malformed request, unauthorized tool, unauthorized role, scope violation, stale request, duplicate replay, call-budget exhaustion, timeout, adapter failure, and output-limit violation. Rejected requests do not invoke the adapter.

## Critical review

- **Unsafe temptation:** treat a timeout as `{"results": [], "count": 0}`. This falsely converts unknown execution into a verified negative result and can mislead downstream research.
- **Trade-off:** deterministic fixtures provide reproducible tests but do not model real provider latency, network partitions, provider authentication, or external side effects.
- **Improvement:** idempotency reservation and call-budget enforcement occur before adapter invocation; a regression test verifies repeated keys are not executed twice.
- **Residual risks:** state is in-memory and process-local; a production multi-worker system would need an atomic durable store. The synthetic timeout is a deterministic classification fixture, not an operating-system-enforced wall-clock cancellation. The cost budget is represented as a policy limit because this offline adapter has no real provider billing.

## Test and evidence locations

- `tests/`: contract, primary, boundary, recovery, and regression tests.
- `traces/demo_trace.json`: redacted normal-path trace.
- `traces/timeout_trace.json`: explicit timeout trace.
- `reports/test_matrix.md`: test coverage matrix and recorded test result.
- `evidence/defect_record.md`: intentionally failing unsafe-design fixture and corrected behavior.

## Status and recovery

- `completed`: bounded adapter result and evidence ID available.
- `blocked`: authorization/validation/state policy rejected the request; correct the cause, do not blindly retry.
- `timed_out`: outcome is unknown; never infer no results.
- `failed`: adapter or output processing failed; inspect error code and correct the adapter/configuration.
- `unresolved`: no registered adapter or independent resolution is available; quarantine for verification.

## Privacy and secrets

Only synthetic fixtures are included. The trace stores correlation ID, status, timing, count, evidence ID, and static provenance; it deliberately omits query text and arguments. No API keys, tokens, credentials, or personal data are needed.

## Walkthrough

1. Construct an `ExecutionRequest` with a correlation ID and idempotency key.
2. `ToolExecutor.execute()` validates the contract and policy before reserving execution.
3. The deterministic adapter returns fixture-backed hits or raises a synthetic timeout/failure.
4. The executor bounds output, assigns an evidence ID, and returns an explicit terminal status.
5. Run `pytest` and inspect the redacted JSON traces and test matrix.

## Limitations

This is a single-process teaching implementation, not a production executor. It has no live search provider, distributed lock, persistent replay ledger, real billing integration, or hard asynchronous cancellation. These omissions are intentional because the assessment requires deterministic behavior and synthetic fixtures.


## Interactive web console

A Streamlit interface provides tabs for overview, guarded execution, policy/safety, redacted evidence traces, and test guidance.

Run locally from the repository root:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Open http://localhost:8501. The interface uses deterministic fixtures only; it does not make live web requests. Session evidence is in-memory and resets when the app restarts.
