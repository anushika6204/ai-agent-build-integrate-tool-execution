"""Regression: never interpret an empty adapter response as proof of a result."""
from build_and_integrate_tool_execution import ExecutionRequest, ToolExecutor, ToolStatus
from build_and_integrate_tool_execution.core import DeterministicSearchAdapter


def test_empty_result_is_completed_but_not_evidence_of_a_match():
    request = ExecutionRequest("test-00000009", "search", {"q": "none"},
                               "researcher", "public_research",
                               "key-00000009", 1000, 2000)
    adapter = DeterministicSearchAdapter(hits=[])
    outcome = ToolExecutor(adapter=adapter).execute(request)
    assert outcome.status is ToolStatus.COMPLETED
    assert outcome.data["count"] == 0
    assert outcome.verified
    assert outcome.evidence_id
