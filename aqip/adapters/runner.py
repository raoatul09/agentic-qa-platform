"""Execution adapters. Commands are opt-in and configured by the operator."""
import os, shlex, subprocess, time
from aqip.config import settings

def execute_mock(test: dict, index: int) -> dict:
    # Predictable demo: one failure makes failure triage visible.
    failed = test["id"] == "QA-003"
    return {"test_id":test["id"],"title":test["title"],"priority":test.get("priority","P2"),
            "framework":"mock","status":"failed" if failed else "passed",
            "duration_seconds":round(1.1 + index * 0.37, 2),
            "error":"ElementNotInteractableException: simulated timing failure" if failed else None,
            "logs":"Mock runner: deterministic demonstration execution.","screenshot":None}

def execute_command(test: dict, framework: str) -> dict:
    template = settings.selenium_command if framework == "selenium" else settings.playwright_command
    if not template:
        raise RuntimeError(f"{framework} command is not configured. Set the corresponding command in .env, or use mock mode.")
    # Avoid shell=True. A test ID is passed as a single formatted argument.
    command = shlex.split(template.format(test_id=test["id"]))
    started = time.time()
    result = subprocess.run(command, capture_output=True, text=True, timeout=600, cwd=os.getcwd())
    return {"test_id":test["id"],"title":test["title"],"priority":test.get("priority","P2"),
            "framework":framework,"status":"passed" if result.returncode == 0 else "failed",
            "duration_seconds":round(time.time()-started,2),"error":result.stderr[-4000:] if result.returncode else None,
            "logs":(result.stdout + "\n" + result.stderr)[-8000:],"screenshot":None}

def execute(test: dict, framework: str) -> dict:
    if framework == "mock": return execute_mock(test, int(test["id"].split("-")[-1]))
    return execute_command(test, framework)
