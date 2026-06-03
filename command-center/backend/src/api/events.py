from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from src.db.database import get_db
from src.db.models import Event

router = APIRouter(prefix="/api/events", tags=["Events"])


@router.get("")
async def list_events(
    event_type: Optional[str] = Query(None, alias="type"),
    agent_id: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Event).order_by(desc(Event.timestamp))
    if event_type:
        query = query.filter(Event.event_type == event_type)
    if agent_id:
        query = query.filter(Event.agent_id == agent_id)
    if severity:
        query = query.filter(Event.severity == severity.upper())

    total = query.count()
    events = query.offset(offset).limit(limit).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "entries": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "agent_id": e.agent_id,
                "server_id": e.server_id,
                "workflow_id": e.workflow_id,
                "task_id": e.task_id,
                "severity": e.severity,
                "message": e.message,
                "timestamp": e.timestamp.isoformat() if e.timestamp else None,
            }
            for e in events
        ],
    }
