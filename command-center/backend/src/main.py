import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.db.database import init_db, get_db
from src.api import agents, servers, tasks, workflows, events, approvals, dashboard, logs, reports, tools, settings
from sqlalchemy.orm import Session
from src.db.models import Agent, McpServer, Event

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="StealthO Command Center API",
    description="Backend API for the StealthO Agent Command Center dashboard",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents.router)
app.include_router(servers.router)
app.include_router(tasks.router)
app.include_router(workflows.router)
app.include_router(events.router)
app.include_router(approvals.router)
app.include_router(dashboard.router)
app.include_router(logs.router)
app.include_router(reports.router)
app.include_router(tools.router)
app.include_router(settings.router)


@app.get("/api/health")
async def health_check(db: Session = Depends(get_db)):
    import subprocess
    checks = {}

    try:
        db.query(Event).first()
        checks["database"] = "ok"
    except Exception as e:
        checks["database"] = f"error: {e}"

    try:
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.ID}}"],
            capture_output=True, text=True, timeout=5,
        )
        if result.returncode == 0:
            containers = [c for c in result.stdout.strip().split("\n") if c.strip()]
            checks["docker"] = f"ok ({len(containers)} containers)"
        else:
            checks["docker"] = "unavailable"
    except (FileNotFoundError, subprocess.TimeoutExpired):
        checks["docker"] = "unavailable"

    try:
        event_count = db.query(Event).count()
        agent_count = db.query(Agent).count()
        server_count = db.query(McpServer).count()
        checks["data"] = f"ok ({agent_count} agents, {server_count} servers, {event_count} events)"
    except Exception as e:
        checks["data"] = f"error: {e}"

    all_ok = all("ok" in str(v) for v in checks.values())
    return {
        "status": "healthy" if all_ok else "degraded",
        "service": "command-center-backend",
        "checks": checks,
    }


frontend_build = PROJECT_ROOT / "StealthO-MCP-Hub" / "command-center" / "frontend" / "dist"
if frontend_build.exists():
    app.mount("/", StaticFiles(directory=str(frontend_build), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8001, reload=True)
