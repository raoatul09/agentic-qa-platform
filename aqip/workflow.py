from uuid import uuid4
from datetime import datetime, timezone
from aqip.providers import get_provider
from aqip.agents.requirement import analyse
from aqip.agents.planner import plan
from aqip.agents.failure import analyse_failure
from aqip.agents.reporting import build_report
from aqip.adapters.runner import execute
from aqip.store import save_workflow

def run_workflow(requirement: str, framework: str = "mock", provider_name: str | None = None) -> dict:
    provider = get_provider(provider_name)
    workflow_id = str(uuid4())[:8]
    events = []
    def event(agent, message, status="completed"):
        events.append({"time":datetime.now(timezone.utc).isoformat(),"agent":agent,"message":message,"status":status})
    analysis = analyse(provider, requirement)
    event("Requirement Analyst", f"Identified {len(analysis.get('scenarios', []))} scenarios and {len(analysis.get('risks', []))} risks")
    planning = plan(provider, analysis)
    tests = planning.get("tests", [])
    event("Test Planner", f"Selected {len(tests)} test cases; {len(planning.get('coverage_gaps', []))} coverage gaps")
    executions = []
    for test in tests:
        selected_framework = framework
        if framework == "both":
            # MVP policy: alternate adapters to exercise both integrations.
            selected_framework = "selenium" if len(executions) % 2 == 0 else "playwright"
        if framework == "mock": selected_framework = "mock"
        result = execute(test, selected_framework)
        executions.append(result)
        event("Execution Agent", f"{test['id']}: {result['status']} via {selected_framework}", result["status"])
    failures = []
    for execution in executions:
        if execution["status"] == "failed":
            triage = analyse_failure(provider, execution)
            triage["test_id"] = execution["test_id"]
            failures.append(triage)
            event("Failure Analyst", f"Triaged {execution['test_id']} as {triage.get('classification','unknown')}")
    report = build_report(executions, failures, planning.get("coverage_gaps", []))
    event("QA Reporter", "Generated risk-based execution report")
    result = {"workflow_id":workflow_id,"status":"completed","requirement":requirement,
              "provider":provider_name or "configured_default","framework":framework,
              "requirement_analysis":analysis,"planned_tests":tests,"executions":executions,
              "failure_analysis":failures,"report":report,"events":events}
    save_workflow(result)
    return result
