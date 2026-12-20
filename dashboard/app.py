import os, requests, streamlit as st

API_URL = os.getenv("AQIP_API_URL", "http://localhost:8000")
st.set_page_config(page_title="AQIP | Agentic QA", page_icon="🧪", layout="wide")
st.title("🧪 Agentic QA Intelligence Platform")
st.caption("Requirement intelligence → risk-based planning → browser execution → failure triage → release insight")

with st.sidebar:
    st.header("Workflow configuration")
    framework = st.selectbox("Execution mode", ["mock", "both", "selenium", "playwright"], index=0,
        help="Use mock for the ready-to-run demo. Real adapters require commands in .env.")
    provider = st.selectbox("LLM provider", ["mock", "openai", "anthropic"], index=0)
    st.divider()
    st.caption("Mock mode requires no API keys or browser framework setup.")

sample = "As a customer, I want to submit a loan application with PAN, mobile number and monthly income so that the lender can evaluate my eligibility. The system must validate input formats, enforce mandatory fields, prevent duplicate submissions and show an application reference after successful submission."
requirement = st.text_area("Requirement / user story", value=sample, height=170)
run = st.button("▶ Run Agentic QA Workflow", type="primary", use_container_width=True)

if run:
    if len(requirement.strip()) < 10:
        st.error("Please enter a meaningful requirement.")
    else:
        with st.spinner("Agents are analysing, planning, executing and reporting..."):
            try:
                response = requests.post(f"{API_URL}/workflows", json={"requirement":requirement,"framework":framework,"provider":provider}, timeout=900)
                response.raise_for_status()
                st.session_state["latest_workflow"] = response.json()
            except requests.RequestException as exc:
                st.error(f"Could not run workflow: {exc}")

result = st.session_state.get("latest_workflow")
if result:
    report = result["report"]
    st.divider()
    st.subheader(f"Workflow {result['workflow_id']} · {result['status'].upper()}")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total tests", report["total"])
    c2.metric("Passed", report["passed"])
    c3.metric("Failed", report["failed"])
    c4.metric("Pass rate", f"{report['pass_rate']}%")
    st.progress(report["pass_rate"] / 100 if report["total"] else 0)
    st.subheader("Agent activity")
    for item in result["events"]:
        icon = "✅" if item["status"] == "completed" else ("⚠️" if item["status"] == "failed" else "ℹ️")
        st.write(f"{icon} **{item['agent']}** — {item['message']}")
    left,right = st.columns(2)
    with left:
        st.subheader("Requirement analysis")
        st.json(result["requirement_analysis"])
    with right:
        st.subheader("Risk-based test plan")
        st.dataframe(result["planned_tests"], use_container_width=True, hide_index=True)
    st.subheader("Execution results")
    st.dataframe(result["executions"], use_container_width=True, hide_index=True)
    st.subheader("Failure intelligence")
    if result["failure_analysis"]:
        for failure in result["failure_analysis"]:
            with st.expander(f"{failure['test_id']} · {failure['classification']}", expanded=True):
                st.write(failure.get("probable_root_cause"))
                st.write("Recommended actions:")
                for action in failure.get("recommended_actions", []): st.write(f"- {action}")
                st.caption(f"Confidence: {failure.get('confidence', 0):.0%} · Confirmed defect: {failure.get('confirmed_defect', False)}")
    else: st.success("No failed tests to triage.")
    st.subheader("Release insight")
    st.warning(f"{report['release_recommendation']} — {report['summary']}")
    if report["coverage_gaps"]:
        st.write("Coverage gaps:")
        for gap in report["coverage_gaps"]: st.write(f"- {gap}")
    st.download_button("Download workflow JSON", data=__import__('json').dumps(result, indent=2), file_name=f"aqip-{result['workflow_id']}.json", mime="application/json")

with st.expander("Previous workflow runs"):
    try:
        history = requests.get(f"{API_URL}/workflows", timeout=5).json()
        if history:
            st.dataframe([{"workflow_id":x["workflow_id"],"framework":x["framework"],"provider":x["provider"],"total":x["report"]["total"],"pass_rate":x["report"]["pass_rate"],"recommendation":x["report"]["release_recommendation"]} for x in history], use_container_width=True, hide_index=True)
        else: st.caption("No saved runs yet.")
    except requests.RequestException: st.caption("Start the API server to view workflow history.")
