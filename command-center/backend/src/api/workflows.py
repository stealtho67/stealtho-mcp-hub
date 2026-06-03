from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.services import workflow_service

router = APIRouter(prefix="/api/workflows", tags=["Workflows"])

WORKFLOW_TEMPLATES = [
    {
        "id": "wf-tpl-build-mcp",
        "name": "Build MCP Server",
        "description": "Scaffold, build, and deploy a new MCP server with Docker support.",
        "steps": [
            {"name": "Research Requirements", "description": "Analyze requirements and design server spec", "agent_id": "claude-code"},
            {"name": "Scaffold Project", "description": "Create project structure with TypeScript and tests", "agent_id": "codex"},
            {"name": "Implement Tools", "description": "Implement MCP tool handlers with validation", "agent_id": "codex"},
            {"name": "Dockerize", "description": "Create Dockerfile and docker-compose config", "agent_id": "codex"},
            {"name": "Review & QA", "description": "Code review and integration testing", "agent_id": "opencode"},
            {"name": "Deploy", "description": "Deploy to production MCP hub", "agent_id": "opencode"},
        ],
    },
    {
        "id": "wf-tpl-debug-mcp",
        "name": "Debug MCP Hub",
        "description": "Diagnose and fix issues in the MCP hub infrastructure.",
        "steps": [
            {"name": "Collect Logs", "description": "Gather logs from all MCP servers", "agent_id": "agent-zero"},
            {"name": "Analyze Errors", "description": "Scan for error patterns and anomalies", "agent_id": "codex"},
            {"name": "Root Cause Analysis", "description": "Determine root cause of each issue", "agent_id": "opencode"},
            {"name": "Implement Fixes", "description": "Apply fixes and patches", "agent_id": "codex"},
            {"name": "Verify Recovery", "description": "Run health checks and integration tests", "agent_id": "opencode"},
        ],
    },
    {
        "id": "wf-tpl-youtube",
        "name": "Analyze YouTube Tutorial",
        "description": "Scrape, transcribe, and extract actionable knowledge from a tutorial video.",
        "steps": [
            {"name": "Get Transcript", "description": "Fetch video transcript via API", "agent_id": "claude-code"},
            {"name": "Summarize Content", "description": "Extract key concepts and steps", "agent_id": "claude-code"},
            {"name": "Extract Code Snippets", "description": "Parse and save code from tutorial", "agent_id": "codex"},
            {"name": "Create Implementation Plan", "description": "Plan how to apply learnings", "agent_id": "hermes"},
        ],
    },
    {
        "id": "wf-tpl-health-check",
        "name": "System Health Check",
        "description": "Comprehensive system audit and health verification.",
        "steps": [
            {"name": "Container Health", "description": "Check all Docker containers status", "agent_id": "agent-zero"},
            {"name": "Disk Usage", "description": "Audit disk space and clean temp files", "agent_id": "agent-zero"},
            {"name": "Log Analysis", "description": "Scan logs for error patterns", "agent_id": "codex"},
            {"name": "Security Scan", "description": "Check for vulnerabilities", "agent_id": "codex"},
            {"name": "Generate Report", "description": "Compile health report", "agent_id": "opencode"},
        ],
    },
]


@router.get("/templates")
async def get_workflow_templates():
    return WORKFLOW_TEMPLATES


@router.get("")
async def list_workflows(db: Session = Depends(get_db)):
    return workflow_service.get_workflows(db)


@router.post("")
async def create_workflow(body: dict, db: Session = Depends(get_db)):
    return workflow_service.create_workflow(db, body)


@router.get("/{workflow_id}")
async def get_workflow(workflow_id: str, db: Session = Depends(get_db)):
    wf = workflow_service.get_workflow_detail(db, workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return wf


@router.post("/{workflow_id}/start")
async def start_workflow(workflow_id: str, db: Session = Depends(get_db)):
    wf = workflow_service.start_workflow(db, workflow_id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return wf
