# Reproducible defect record

**Defect:** an unsafe implementation maps `TimeoutError` to an empty result list and reports success.

**Why it matters:** an empty result is interpreted as verified absence, although a timeout means the tool outcome is unknown.

**Minimal failing fixture (unsafe behavior):**

```python
def unsafe_execute(adapter, query):
    try:
        return {"status": "completed", "results": adapter.search(query)}
    except TimeoutError:
        return {"status": "completed", "results": []}  # defect
```

**Expected assertion:**

```python
assert result["status"] == "timed_out"
```

The guarded implementation instead returns `ToolStatus.TIMED_OUT`, `data=None`, and an explicit `execution_timeout` code. `tests/test_recovery.py::test_timeout_is_not_empty_success` is the regression proof.
