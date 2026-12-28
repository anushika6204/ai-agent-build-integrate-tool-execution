import pytest
from build_and_integrate_tool_execution import ExecutionRequest


def test_valid_request_contract(make_request):
    make_request().validate()


@pytest.mark.parametrize("field,value", [
    ("correlation_id", ""), ("tool_name", ""), ("requested_by", ""),
    ("scope", ""), ("idempotency_key", ""),
])
def test_required_fields_rejected(make_request, field, value):
    with pytest.raises(ValueError):
        make_request(**{field: value}).validate()


def test_expiry_must_follow_creation(make_request):
    with pytest.raises(ValueError, match="expiry"):
        make_request(expires_at=1000).validate()


def test_non_mapping_arguments_rejected(make_request):
    with pytest.raises(ValueError, match="mapping"):
        make_request(arguments=[]).validate()
