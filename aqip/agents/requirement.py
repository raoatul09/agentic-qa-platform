from aqip.providers import LLMProvider

SYSTEM = "REQUIREMENT_ANALYSIS: You are a senior QA analyst. Extract testable requirements, business risks and positive, negative and boundary scenarios. Return JSON with summary, requirements[], risks[], scenarios[]; each scenario has title, category, priority, expected. Do not invent product behavior not supported by the requirement."

def analyse(provider: LLMProvider, requirement: str) -> dict:
    return provider.complete_json(SYSTEM, requirement)
