# Test matrix

| Requirement | Test coverage |
|---|---|
| Required fields and request schema | `tests/test_contract.py` |
| Normal deterministic search and evidence | `tests/test_primary.py` |
| Bounded results | `tests/test_primary.py` |
| Tool, role, and scope authorization | `tests/test_boundary.py` |
| Malformed arguments and query size | `tests/test_boundary.py` |
| Stale request rejection | `tests/test_boundary.py` |
| Duplicate replay rejection | `tests/test_boundary.py` |
| Call budget | `tests/test_boundary.py` |
| Explicit timeout, not empty success | `tests/test_recovery.py` |
| Adapter failure classification | `tests/test_recovery.py` |
| Redacted provenance trace | `tests/test_recovery.py` |
| Regression against empty-result confusion | `tests/test_regression.py` |

Run `python -m pytest -q` to reproduce the test output. The checked-in `test_run.txt` records the test run performed while preparing this archive.
