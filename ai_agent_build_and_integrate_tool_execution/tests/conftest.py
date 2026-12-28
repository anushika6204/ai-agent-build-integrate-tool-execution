import pytest
from build_and_integrate_tool_execution import ExecutionRequest, ToolExecutor


@pytest.fixture
def make_request():
    def factory(**overrides):
        values = dict(
            correlation_id="test-00000001", tool_name="search",
            arguments={"q": "tool execution"}, requested_by="researcher",
            scope="public_research", idempotency_key="key-00000001",
            created_at=1000, expires_at=2000,
        )
        values.update(overrides)
        return ExecutionRequest(**values)
    return factory


@pytest.fixture
def executor():
    return ToolExecutor()
