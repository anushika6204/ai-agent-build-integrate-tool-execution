from build_and_integrate_tool_execution import ToolStatus
from build_and_integrate_tool_execution.core import DeterministicSearchAdapter


def test_search_success_is_verified(executor, make_request):
    outcome = executor.execute(make_request())
    assert outcome.status is ToolStatus.COMPLETED
    assert outcome.verified
    assert 0 < outcome.result_count <= executor.policy.max_results
    assert outcome.data["count"] == outcome.result_count
    assert outcome.evidence_id.startswith("ev-")


def test_request_is_not_result(executor, make_request):
    request = make_request()
    assert not hasattr(request, "status")
    outcome = executor.execute(request)
    assert outcome.status is ToolStatus.COMPLETED


def test_results_are_bounded():
    adapter = DeterministicSearchAdapter()
    from build_and_integrate_tool_execution import ToolExecutor, ExecutionPolicy
    outcome = ToolExecutor(ExecutionPolicy(max_results=1), adapter).execute(
        __import__("tests.conftest", fromlist=["x"]) if False else
        __import__("build_and_integrate_tool_execution").ExecutionRequest(
            "test-00000002", "search", {"q": "tool"}, "researcher",
            "public_research", "key-00000002", 1000, 2000))
    assert outcome.result_count == 1
