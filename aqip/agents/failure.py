from aqip.providers import LLMProvider

SYSTEM = "FAILURE_ANALYSIS: You are a QA failure triage specialist. Classify evidence as application_defect, automation_issue, environment_issue, test_data_issue or intermittent. Return JSON with classification, probable_root_cause, confidence (0..1), recommended_actions[], confirmed_defect (boolean). Never claim a defect is confirmed from insufficient evidence."

def analyse_failure(provider: LLMProvider, execution: dict) -> dict:
    return provider.complete_json(SYSTEM, str(execution))
