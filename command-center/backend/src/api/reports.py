from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pathlib import Path
import json

from src.db.database import get_db
from src.db.models import Event, Workflow

router = APIRouter(prefix="/api/reports", tags=["Reports"])

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
REPORTS_DIR = WORKSPACE_ROOT / "workspace" / "reports"


@router.get("")
async def list_reports(
    type_filter: Optional[str] = Query(None, alias="type"),
    agent: Optional[str] = Query(None),
    project: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    reports = []

    completed_workflows = (
        db.query(Workflow)
        .filter(Workflow.status == "completed")
        .order_by(desc(Workflow.updated_at))
        .limit(limit)
        .all()
    )
    for wf in completed_workflows:
        reports.append({
            "id": f"wf-report-{wf.id}",
            "title": f"Workflow: {wf.name}",
            "type": "build",
            "agent": wf.assigned_agents or "system",
            "project": "System",
            "created_at": wf.updated_at.isoformat() if wf.updated_at else "",
            "summary": f"Workflow '{wf.name}' completed with status {wf.status}",
        })

    if REPORTS_DIR.exists():
        for report_file in sorted(REPORTS_DIR.glob("*.json"), reverse=True):
            try:
                data = json.loads(report_file.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    data.setdefault("id", report_file.stem)
                    data.setdefault("created_at", "")
                    data.setdefault("type", "report")
                    data.setdefault("agent", "system")
                    data.setdefault("project", "")
                    data.setdefault("summary", "")
                    data.setdefault("title", report_file.stem)
                    reports.append(data)
            except (json.JSONDecodeError, OSError):
                pass

    events = (
        db.query(Event)
        .filter(Event.event_type.in_(["report.created", "workflow.completed"]))
        .order_by(desc(Event.timestamp))
        .limit(limit)
        .all()
    )
    for e in events:
        reports.append({
            "id": f"evt-report-{e.id}",
            "title": e.message[:60],
            "type": "report",
            "agent": e.agent_id or "system",
            "project": "",
            "created_at": e.timestamp.isoformat() if e.timestamp else "",
            "summary": e.message,
        })

    reports.sort(key=lambda r: r.get("created_at", ""), reverse=True)

    if type_filter:
        reports = [r for r in reports if r.get("type") == type_filter]
    if agent:
        reports = [r for r in reports if agent.lower() in r.get("agent", "").lower()]
    if project:
        reports = [r for r in reports if project.lower() in r.get("project", "").lower()]

    total = len(reports)
    page = reports[offset:offset + limit]

    return {"entries": page, "total": total, "limit": limit, "offset": offset}
