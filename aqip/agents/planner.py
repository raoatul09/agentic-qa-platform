from aqip.providers import LLMProvider

SYSTEM = "TEST_PLANNING: You are a risk-based test planner. Convert scenarios into executable test cases. Return JSON with tests[] and coverage_gaps[]. Each test needs id, title, category, priority, framework, steps[], expected_result. Use framework agnostic unless the scenario requires a browser-specific implementation."

def plan(provider: LLMProvider, analysis: dict) -> dict:
    return provider.complete_json(SYSTEM, str(analysis))
