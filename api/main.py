"""
api/main.py

FastAPI backend exposing the RepoAudit pipeline as a REST API.
Thin wrapper only — no new logic here, just HTTP plumbing around
tools/audit_pipeline.py and agent/react_agent.py.

Run with: uvicorn api.main:app --reload
Swagger docs auto-generated at: http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from tools.audit_pipeline import run_full_audit
from tools.readme_generator import generate_full_readme
from agent.react_agent import run_agent

app = FastAPI(
    title="RepoAudit API",
    description="Autonomous GitHub repository auditing agent — documentation "
                 "consistency, code quality, security, and test coverage analysis.",
    version="1.0.0",
)


class AuditRequest(BaseModel):
    repo_url: str


class FindingResponse(BaseModel):
    rule_id: str
    category: str
    message: str
    suggestion: str
    priority: str
    estimated_fix_minutes: int


class AuditResponse(BaseModel):
    repo_url: str
    language: str
    frameworks: list[str]
    stars: int
    forks: int
    license: str
    description: str
    overall_score: float
    category_scores: dict[str, float]
    findings: list[FindingResponse]
    badges: str
    report_markdown: str


class GeneratedReadmeResponse(BaseModel):
    repo_url: str
    readme_markdown: str


class AgentSummaryResponse(BaseModel):
    repo_url: str
    summary: str


@app.get("/")
def root():
    """Health check — confirms the API is running."""
    return {"status": "RepoAudit API is running", "docs": "/docs"}


@app.post("/audit", response_model=AuditResponse)
def audit_repo(request: AuditRequest):
    """
    Runs the complete audit pipeline (fetch, structure, consistency,
    code quality, secrets, tests, scoring) and returns structured results.
    This is FAST relative to /audit/agent since it skips the LLM
    reasoning layer — use this for the UI's main results view.
    """
    try:
        result = run_full_audit(request.repo_url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Audit failed: {str(e)}")

    return AuditResponse(
        repo_url=request.repo_url,
        language=result["factsheet"].language,
        frameworks=result["factsheet"].frameworks,
        stars=result["metadata"]["stars"],
        forks=result["metadata"]["forks"],
        license=result["metadata"]["license"],
        description=result["metadata"]["description"],
        overall_score=result["score"]["overall_score"],
        category_scores=result["score"]["category_scores"],
        findings=[
            FindingResponse(
                rule_id=f.rule_id,
                category=f.category,
                message=f.message,
                suggestion=f.suggestion,
                priority=f.priority.value,
                estimated_fix_minutes=f.estimated_fix_minutes,
            )
            for f in result["findings"]
        ],
        badges=result["badges"],
        report_markdown=result["report"],
    )


@app.post("/audit/readme", response_model=GeneratedReadmeResponse)
def generate_readme(request: AuditRequest):
    """Runs a full audit and returns a fact-grounded README rewrite."""
    try:
        result = run_full_audit(request.repo_url)
        readme = generate_full_readme(
            repo_url=request.repo_url,
            fs=result["factsheet"],
            findings=result["findings"],
            overall_score=result["score"]["overall_score"],
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"README generation failed: {str(e)}")

    return GeneratedReadmeResponse(repo_url=request.repo_url, readme_markdown=readme)


@app.post("/audit/agent", response_model=AgentSummaryResponse)
def audit_with_agent(request: AuditRequest):
    """
    Runs the full ReAct agent loop — SLOWER than /audit since it includes
    LLM reasoning on top of the pipeline, but returns a synthesized,
    prioritized natural-language summary instead of raw structured data.
    """
    try:
        summary = run_agent(request.repo_url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Agent run failed: {str(e)}")

    return AgentSummaryResponse(repo_url=request.repo_url, summary=summary)