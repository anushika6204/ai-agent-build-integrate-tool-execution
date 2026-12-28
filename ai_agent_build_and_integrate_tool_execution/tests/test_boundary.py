from build_and_integrate_tool_execution import ToolStatus
from build_and_integrate_tool_execution.core import DeterministicSearchAdapter


def test_unauthorized_tool_does_not_invoke_adapter(make_request):
    adapter = DeterministicSearchAdapter()
    from build_and_integrate_tool_execution import ToolExecutor
    outcome = ToolExecutor(adapter=adapter).execute(make_request(tool_name="shell"))
    assert outcome.status is ToolStatus.BLOCKED
    assert adapter.invocations == 0


def test_unauthorized_role_and_scope_do_not_invoke_adapter(make_request):
    adapter = DeterministicSearchAdapter()
    from build_and_integrate_tool_execution import ToolExecutor
    runtime = ToolExecutor(adapter=adapter)
    assert runtime.execute(make_request(requested_by="guest")).status is ToolStatus.BLOCKED
    assert runtime.execute(make_request(scope="private_data")).status is ToolStatus.BLOCKED
    assert adapter.invocations == 0


def test_malformed_arguments_do_not_invoke_adapter(make_request):
    adapter = DeterministicSearchAdapter()
    from build_and_integrate_tool_execution import ToolExecutor
    outcome = ToolExecutor(adapter=adapter).execute(make_request(arguments={"q": ""}))
    assert outcome.status is ToolStatus.BLOCKED
    assert adapter.invocations == 0


def test_stale_request_does_not_invoke_adapter(make_request):
    adapter = DeterministicSearchAdapter()
    from build_and_integrate_tool_execution import ToolExecutor
    outcome = ToolExecutor(adapter=adapter, clock=lambda: 2000).execute(make_request())
    assert outcome.error_code == "stale_request"
    assert adapter.invocations == 0


def test_duplicate_request_does_not_execute_twice(make_request):
    adapter = DeterministicSearchAdapter()
    from build_and_integrate_tool_execution import ToolExecutor
    runtime = ToolExecutor(adapter=adapter)
    assert runtime.execute(make_request()).status is ToolStatus.COMPLETED
    second = runtime.execute(make_request(correlation_id="test-00000002"))
    assert second.error_code == "duplicate_request"
    assert adapter.invocations == 1


def test_call_budget_is_enforced(make_request):
    from build_and_integrate_tool_execution import ToolExecutor, ExecutionPolicy
    adapter = DeterministicSearchAdapter()
    runtime = ToolExecutor(ExecutionPolicy(max_calls=1), adapter)
    runtime.execute(make_request())
    second = runtime.execute(make_request(correlation_id="test-00000002",
                                          idempotency_key="key-00000002"))
    assert second.error_code == "call_budget_exceeded"
    assert adapter.invocations == 1


def test_query_and_output_limits(make_request):
    from build_and_integrate_tool_execution import ToolExecutor, ExecutionPolicy
    adapter = DeterministicSearchAdapter()
    runtime = ToolExecutor(ExecutionPolicy(max_query_chars=3), adapter)
    outcome = runtime.execute(make_request(arguments={"q": "too long"}))
    assert outcome.error_code == "query_too_large"
    assert adapter.invocations == 0
