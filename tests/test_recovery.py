from build_and_integrate_tool_execution import ToolStatus
from build_and_integrate_tool_execution.core import DeterministicSearchAdapter
from build_and_integrate_tool_execution.recovery import recovery_action


def test_timeout_is_not_empty_success(make_request):
    adapter = DeterministicSearchAdapter(delay_seconds=2)
    from build_and_integrate_tool_execution import ToolExecutor
    outcome = ToolExecutor(adapter=adapter).execute(make_request())
    assert outcome.status is ToolStatus.TIMED_OUT
    assert outcome.data is None
    assert not outcome.verified
    assert "unknown" in recovery_action(ToolStatus.TIMED_OUT)


def test_adapter_failure_is_explicit(make_request):
    adapter = DeterministicSearchAdapter(fail=True)
    from build_and_integrate_tool_execution import ToolExecutor
    outcome = ToolExecutor(adapter=adapter).execute(make_request())
    assert outcome.status is ToolStatus.FAILED
    assert outcome.error_code == "adapter_failure"


def test_recovery_exists_for_each_terminal_status():
    for status in ToolStatus:
        assert recovery_action(status)


def test_trace_redacts_query(make_request):
    from build_and_integrate_tool_execution import ToolExecutor
    from build_and_integrate_tool_execution.evidence import trace_record
    outcome = ToolExecutor().execute(make_request(arguments={"q": "private synthetic query"}))
    trace = trace_record(outcome, "search", "researcher")
    assert "private synthetic query" not in str(trace)
    assert trace["correlation_id"] == outcome.correlation_id
