import json
from aqip.config import settings

class LLMProvider:
    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        raise NotImplementedError

class MockProvider(LLMProvider):
    """Deterministic provider so the full demo works without API credentials."""
    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        if "REQUIREMENT_ANALYSIS" in system_prompt:
            return {
                "summary": "Customer loan application submission workflow",
                "requirements": ["Validate applicant identity", "Validate contact details", "Validate income details", "Submit application"],
                "risks": ["Invalid identity data", "Duplicate application", "Boundary income values", "Submission failure"],
                "scenarios": [
                    {"title": "Submit application with valid details", "category": "positive", "priority": "P0", "expected": "Application is submitted and reference number is shown"},
                    {"title": "Reject invalid PAN format", "category": "negative", "priority": "P1", "expected": "Validation message is displayed"},
                    {"title": "Reject invalid mobile number", "category": "negative", "priority": "P1", "expected": "Mobile validation message is displayed"},
                    {"title": "Validate minimum income boundary", "category": "boundary", "priority": "P1", "expected": "Income boundary is enforced"},
                    {"title": "Prevent duplicate application", "category": "negative", "priority": "P1", "expected": "Duplicate submission is blocked"}
                ]
            }
        if "TEST_PLANNING" in system_prompt:
            return {"tests": [
                {"id":"QA-001","title":"Valid loan application submission","category":"positive","priority":"P0","framework":"agnostic","steps":["Enter valid PAN","Enter mobile number","Enter income","Submit application"],"expected_result":"Application reference is generated"},
                {"id":"QA-002","title":"Invalid PAN validation","category":"negative","priority":"P1","framework":"agnostic","steps":["Enter malformed PAN","Submit application"],"expected_result":"PAN validation is displayed"},
                {"id":"QA-003","title":"Invalid mobile validation","category":"negative","priority":"P1","framework":"agnostic","steps":["Enter invalid mobile","Submit application"],"expected_result":"Mobile validation is displayed"},
                {"id":"QA-004","title":"Minimum income boundary","category":"boundary","priority":"P1","framework":"agnostic","steps":["Enter minimum income","Submit application"],"expected_result":"Income rule is enforced"},
                {"id":"QA-005","title":"Duplicate application prevention","category":"negative","priority":"P1","framework":"agnostic","steps":["Submit an application","Repeat submission"],"expected_result":"Duplicate is blocked"}
            ], "coverage_gaps": ["PAN checksum edge cases", "Concurrent duplicate submissions", "API timeout during submission"]}
        if "FAILURE_ANALYSIS" in system_prompt:
            return {"classification":"automation_issue","probable_root_cause":"The demo adapter intentionally simulates an element timing failure; in a real run, inspect the screenshot, DOM state and wait condition.","confidence":0.78,"recommended_actions":["Check whether a loading overlay is present","Prefer an explicit wait for the element to be visible and enabled","Review locator stability"],"confirmed_defect":False}
        return {"summary":"Execution completed. Review failures and risk before release.","release_recommendation":"REVIEW_REQUIRED"}

class OpenAIProvider(LLMProvider):
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI(api_key=settings.openai_api_key)
    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        response = self.client.chat.completions.create(
            model=settings.openai_model,
            response_format={"type":"json_object"},
            messages=[{"role":"system","content":system_prompt},{"role":"user","content":user_prompt}],
            temperature=0.2,
        )
        return json.loads(response.choices[0].message.content or "{}")

class AnthropicProvider(LLMProvider):
    def __init__(self):
        from anthropic import Anthropic
        self.client = Anthropic(api_key=settings.anthropic_api_key)
    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        response = self.client.messages.create(
            model=settings.anthropic_model, max_tokens=3000, temperature=0.2,
            system=system_prompt + " Return only valid JSON, without markdown fences.",
            messages=[{"role":"user","content":user_prompt}],
        )
        text = "\n".join(block.text for block in response.content if getattr(block, "type", "") == "text")
        return json.loads(text)

def get_provider(name: str | None = None) -> LLMProvider:
    selected = (name or settings.llm_provider).lower()
    if selected == "openai":
        if not settings.openai_api_key: raise ValueError("OPENAI_API_KEY is missing")
        return OpenAIProvider()
    if selected in ("anthropic", "claude"):
        if not settings.anthropic_api_key: raise ValueError("ANTHROPIC_API_KEY is missing")
        return AnthropicProvider()
    return MockProvider()
