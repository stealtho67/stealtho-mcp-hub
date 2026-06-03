from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from src.db.database import get_db
from src.db.models import Agent, McpServer, Task, Approval, Event, Workflow
from src.services import agent_service, mcp_service, docker_service

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("")
async def get_dashboard(db: Session = Depends(get_db)):
    agent_service.sync_agents_from_filesystem(db)
    mcp_service.sync_servers(db)

    agent_count = db.query(func.count(Agent.id)).scalar() or 0
    active_agents = (
        db.query(func.count(Agent.id))
        .filter(Agent.status.in_(["active", "working", "busy"]))
        .scalar()
        or 0
    )

    server_count = db.query(func.count(McpServer.id)).scalar() or 0
    enabled_servers = (
        db.query(func.count(McpServer.id))
        .filter(McpServer.enabled == True)
        .scalar()
        or 0
    )

    active_tasks = (
        db.query(func.count(Task.id))
        .filter(Task.status.in_(["pending", "in_progress", "running"]))
        .scalar()
        or 0
    )
    total_tasks = db.query(func.count(Task.id)).scalar() or 0

    pending_approvals = (
        db.query(func.count(Approval.id))
        .filter(Approval.status == "pending")
        .scalar()
        or 0
    )

    recent_events = (
        db.query(Event)
        .order_by(desc(Event.timestamp))
        .limit(10)
        .all()
    )

    running_workflows = (
        db.query(func.count(Workflow.id))
        .filter(Workflow.status == "running")
        .scalar()
        or 0
    )

    docker = docker_service.get_docker_status()

    return {
        "agents": {
            "total": agent_count,
            "active": active_agents,
            "idle": agent_count - active_agents,
        },
        "servers": {
            "total": server_count,
            "enabled": enabled_servers,
        },
        "tasks": {
            "active": active_tasks,
            "total": total_tasks,
        },
        "approvals": {
            "pending": pending_approvals,
        },
        "workflows": {
            "running": running_workflows,
        },
        "docker": {
            "status": docker.get("status"),
            "stats": docker.get("stats", {}),
        },
        "recent_events": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "severity": e.severity,
                "message": e.message,
                "agent_id": e.agent_id,
                "timestamp": e.timestamp.isoformat() if e.timestamp else None,
            }
            for e in recent_events
        ],
        "system_health": _compute_system_health(docker),
    }


def _compute_system_health(docker: dict) -> str:
    if docker.get("status") == "unavailable":
        return "degraded"
    return "healthy"
