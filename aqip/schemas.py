from pydantic import BaseModel, Field
from typing import Literal, Any

class WorkflowRequest(BaseModel):
    requirement: str = Field(min_length=10, max_length=10000)
    framework: Literal["mock", "selenium", "playwright", "both"] = "mock"
    provider: Literal["mock", "openai", "anthropic"] | None = None

class TestCase(BaseModel):
    id: str
    title: str
    category: str = "functional"
    priority: Literal["P0", "P1", "P2", "P3"] = "P2"
    framework: Literal["selenium", "playwright", "agnostic"] = "agnostic"
    steps: list[str] = []
    expected_result: str = ""

class WorkflowResult(BaseModel):
    workflow_id: str
    status: str
    requirement_analysis: dict[str, Any]
    planned_tests: list[dict[str, Any]]
    executions: list[dict[str, Any]]
    failure_analysis: list[dict[str, Any]]
    report: dict[str, Any]
    events: list[dict[str, Any]]
