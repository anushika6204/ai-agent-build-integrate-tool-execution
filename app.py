from __future__ import annotations
import json, time, uuid
import streamlit as st
from build_and_integrate_tool_execution import ExecutionRequest, ToolExecutor
from build_and_integrate_tool_execution.core import DeterministicSearchAdapter
from build_and_integrate_tool_execution.evidence import trace_record
from build_and_integrate_tool_execution.policy import ExecutionPolicy
st.set_page_config(page_title="Agent Tool Execution Console",page_icon="⚙️",layout="wide")
st.markdown("""<style>.block-container{padding-top:2rem;padding-bottom:3rem}[data-testid="stMetric"]{background:rgba(128,128,128,.07);padding:1rem;border-radius:12px}.hero{padding:1.3rem 1.5rem;border:1px solid rgba(128,128,128,.22);border-radius:15px;margin-bottom:1rem}</style>""",unsafe_allow_html=True)
if "history" not in st.session_state: st.session_state.history=[]
if "calls" not in st.session_state: st.session_state.calls=0
st.title("⚙️ Agent Tool Execution Console")
st.caption("A transparent control surface for policy-guarded, deterministic tool execution.")
with st.sidebar:
 st.header("Runtime controls")
 st.success("Fixture adapter · no external network calls")
 mode=st.selectbox("Execution scenario",["Normal completion","Simulated timeout","Simulated provider failure"])
 st.divider()
 st.markdown("**Safety boundary**")
 st.write("Only the search tool is registered. Requests are validated and authorized before adapter invocation.")
 st.caption("No credentials or API keys are required.")
overview,execute,policy_tab,evidence,guide=st.tabs(["Overview","Execute tool","Policy & safety","Evidence & traces","Test guide"])
with overview:
 st.markdown('<div class="hero"><h3>Guarded execution pipeline</h3><p>Request → contract validation → authorization → state reservation → adapter → bounded result → evidence</p></div>',unsafe_allow_html=True)
 a,b,c=st.columns(3); a.metric("Executions this session",st.session_state.calls); b.metric("Evidence records",len(st.session_state.history)); c.metric("Adapter mode","Fixture-backed")
 st.subheader("What this console demonstrates")
 x,y=st.columns(2)
 x.markdown("- Typed request/result contracts\n- Role, tool and scope authorization\n- Idempotency and call-budget checks")
 y.markdown("- Explicit timeout and failure states\n- Bounded result payloads\n- Redacted correlated evidence")
 st.info("Assessment/demo interface only. It does not perform live web searches or production actions.")
with execute:
 st.subheader("Submit a tool request")
 query=st.text_input("Search query",value="tool execution safety",max_chars=200)
 role=st.selectbox("Caller role",["researcher","operator","viewer"])
 scope=st.selectbox("Requested scope",["public_research","private_data"])
 if st.button("Run guarded execution",type="primary",disabled=not query.strip()):
  adapter=DeterministicSearchAdapter(delay_seconds=1 if mode=="Simulated timeout" else 0,fail=mode=="Simulated provider failure")
  executor=ToolExecutor(policy=ExecutionPolicy(),adapter=adapter); now=int(time.time())
  request=ExecutionRequest(correlation_id="cor-"+uuid.uuid4().hex[:12],tool_name="search",arguments={"q":query},requested_by=role,scope=scope,idempotency_key="idem-"+uuid.uuid4().hex,created_at=now,expires_at=now+60)
  result=executor.execute(request); st.session_state.calls+=1
  trace=trace_record(result,request.tool_name,request.requested_by)
  st.session_state.history.insert(0,{"result":result,"trace":trace}); st.session_state.history=st.session_state.history[:30]
  if result.status.value=="completed": st.success("Execution completed and evidence was generated.")
  elif result.status.value=="blocked": st.warning("Request blocked by contract or policy.")
  elif result.status.value=="timed_out": st.warning("Execution timed out. This is not an empty successful result.")
  else: st.error("Execution ended with status: "+result.status.value)
  st.json({"correlation_id":result.correlation_id,"status":result.status.value,"verified":result.verified,"error_code":result.error_code,"error":result.error,"result_count":result.result_count,"evidence_id":result.evidence_id,"elapsed_ms":result.elapsed_ms,"data":result.data})
 st.caption("Each click creates a fresh request and fresh in-memory executor. State resets when the app restarts.")
with policy_tab:
 st.subheader("Default execution policy"); p=ExecutionPolicy(); left,right=st.columns(2)
 left.markdown("**Authorization**"); left.json({"allowed_tools":sorted(p.allowed_tools),"allowed_roles":sorted(p.allowed_roles),"allowed_scopes":sorted(p.allowed_scopes)})
 right.markdown("**Resource limits**"); right.json({"max_calls":p.max_calls,"max_results":p.max_results,"max_query_chars":p.max_query_chars,"max_output_chars":p.max_output_chars,"timeout_seconds":p.timeout_seconds,"max_cost_units":p.max_cost_units})
 st.warning("Policy is enforced in Python by ToolExecutor; the interface only submits requests and displays outcomes.")
with evidence:
 st.subheader("Session evidence")
 if not st.session_state.history: st.info("No executions yet. Submit a request in the Execute tool tab.")
 for i,item in enumerate(st.session_state.history):
  result,trace=item["result"],item["trace"]
  with st.expander(result.status.value.upper()+" · "+result.correlation_id,expanded=i==0):
   st.write({"evidence_id":result.evidence_id or "Not issued","verified":result.verified,"error_code":result.error_code,"elapsed_ms":result.elapsed_ms,"result_count":result.result_count})
   st.json(trace)
   st.download_button("Download redacted trace",json.dumps(trace,indent=2),file_name=result.correlation_id+"_trace.json",mime="application/json",key="trace_"+str(i)+"_"+result.correlation_id)
 if st.session_state.history and st.button("Clear session evidence"):
  st.session_state.history=[]; st.session_state.calls=0; st.rerun()
with guide:
 st.subheader("Run automated tests")
 st.code('python -m pip install -r requirements.txt\npython -m pip install -e ".[test]"\npython -m pytest -q',language="powershell")
 st.markdown("**Coverage:** contract validation, authorization, stale requests, replay protection, call budgets, timeout/failure classification, redacted evidence and regression behavior.")
 st.markdown("**Limitations:** synthetic fixtures only; in-memory state; simulated timeout; no live provider, database, API credentials or production side effects.")
