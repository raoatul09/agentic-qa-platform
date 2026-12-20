# AQIP — Agentic QA Intelligence Platform

A one-day MVP demonstrating requirement analysis, risk-based test planning, browser test execution adapters, failure triage and QA reporting. Supports OpenAI, Anthropic Claude and a deterministic mock provider.

## 1. Requirements
- Python 3.10+
- Optional: Java 17+ and Maven for an existing Selenium/TestNG project
- Optional: Playwright Python project and installed browsers
- Optional: OpenAI or Anthropic API key

## 2. Install

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

The default provider is `mock`; no API key is needed for the demo.

## 3. Run the API and dashboard

Terminal 1:

```bash
uvicorn aqip.api:app --reload --port 8000
```

Terminal 2:

```bash
streamlit run dashboard/app.py
```

Open http://localhost:8501. Keep execution mode and LLM provider set to `mock`, then click **Run Agentic QA Workflow**.

## 4. Enable a real LLM

Set one provider in `.env`:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4.1-mini
```

Or:

```dotenv
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key
ANTHROPIC_MODEL=claude-3-5-haiku-latest
```

You can also select the provider in the dashboard. Never commit `.env` or API keys.

## 5. Connect your browser automation projects

The adapters execute operator-configured commands. This keeps your existing framework intact and avoids hard-coding project paths into AQIP.

Example `.env` configuration (replace paths and test selectors with your real project conventions):

```dotenv
SELENIUM_COMMAND=mvn -f /absolute/path/to/selenium-project/pom.xml test -Dtest={test_id}
PLAYWRIGHT_COMMAND=pytest -q /absolute/path/to/playwright-project/tests/test_smoke.py
```

The Selenium command must understand the supplied test ID. The Playwright command currently runs the configured pytest target; adapt the command template if you use markers or parametrized test IDs. Select `selenium`, `playwright` or `both` in the dashboard. `both` alternates test cases between the adapters for this MVP; it is not yet a parallel scheduler.

**Safety:** Only configure trusted local commands. The backend runs these commands on the machine hosting AQIP. Do not expose this API to untrusted users. Use a sandbox/container and allowlisted commands before team deployment.

## 6. API

- `GET /health` — health check
- `POST /workflows` — run a workflow
- `GET /workflows` — list recent saved runs
- `GET /docs` — interactive API documentation

Example:

```bash
curl -X POST http://localhost:8000/workflows \\
  -H 'Content-Type: application/json' \\
  -d '{"requirement":"Customer can submit a loan application with valid PAN and income.","framework":"mock","provider":"mock"}'
```

## 7. Tests

```bash
pytest -q
```

## Current MVP boundaries

- Mock mode is deterministic and intentionally simulates one failure so failure analysis is visible.
- Real execution adapters invoke commands; they do not yet parse native Selenium/TestNG or Playwright result formats into individual case outcomes.
- Screenshots and DOM snapshots are not yet collected automatically by the adapters.
- Failure analysis is advisory. A human must verify root cause and approve release decisions.
- SQLite is suitable for a local demo, not distributed production orchestration.

## Next engineering increments

1. Add framework-native result parsers (TestNG XML and pytest JUnit XML).
2. Add screenshot, DOM and browser-console artifact collection.
3. Add a test catalog with stable mappings from requirement IDs to test IDs.
4. Add async job execution, workflow state transitions and retry/idempotency controls.
5. Add RBAC, audit logging, command allowlists and isolated runners.
