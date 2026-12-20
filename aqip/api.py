from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from aqip.schemas import WorkflowRequest
from aqip.workflow import run_workflow
from aqip.store import list_workflows

app = FastAPI(title="AQIP - Agentic QA Intelligence Platform", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501"], allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health(): return {"status":"ok","service":"aqip-api"}

@app.post("/workflows")
def create_workflow(request: WorkflowRequest):
    try:
        return run_workflow(request.requirement, request.framework, request.provider)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/workflows")
def get_workflows(): return list_workflows()
