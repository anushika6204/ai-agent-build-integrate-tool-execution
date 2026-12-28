import json
from pathlib import Path
from build_and_integrate_tool_execution import ExecutionRequest, ToolExecutor
from build_and_integrate_tool_execution.evidence import trace_record


request_data = json.loads(Path("examples/build_and_integrate_tool_execution.json").read_text())
request = ExecutionRequest(**request_data)
runtime = ToolExecutor()
result = runtime.execute(request)
trace = trace_record(result, request.tool_name, request.requested_by)
Path("traces/demo_trace.json").write_text(json.dumps(trace, indent=2) + "\n")
print(json.dumps({
    "correlation_id": result.correlation_id,
    "status": result.status.value,
    "result_count": result.result_count,
    "evidence_id": result.evidence_id,
}, indent=2))
