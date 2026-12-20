def build_report(executions: list[dict], failures: list[dict], gaps: list[str]) -> dict:
    total = len(executions)
    passed = sum(1 for x in executions if x["status"] == "passed")
    failed = total - passed
    rate = round((passed / total) * 100, 1) if total else 0
    critical_failures = sum(1 for x in executions if x["status"] == "failed" and x.get("priority") == "P0")
    recommendation = "BLOCK_RELEASE" if critical_failures else ("REVIEW_REQUIRED" if failed or gaps else "READY_FOR_HUMAN_APPROVAL")
    return {"total":total,"passed":passed,"failed":failed,"pass_rate":rate,"critical_failures":critical_failures,
            "coverage_gaps":gaps,"release_recommendation":recommendation,
            "summary":f"{passed}/{total} tests passed ({rate}%). {failed} failures require triage. This is decision support, not an autonomous release approval."}
