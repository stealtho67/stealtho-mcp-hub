import datetime
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.db.models import Task, Event

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.get("")
async def list_tasks(
    status: Optional[str] = Query(None),
    project: Optional[str] = Query(None),
    agent_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Task).order_by(Task.created_at.desc())
    if status:
        query = query.filter(Task.status == status)
    if project:
        query = query.filter(Task.project == project)
    if agent_id:
        query = query.filter(Task.agent_id == agent_id)
    tasks = query.all()
    return [
        {
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "project": t.project,
            "agent_id": t.agent_id,
            "status": t.status,
            "priority": t.priority,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "updated_at": t.updated_at.isoformat() if t.updated_at else None,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None,
        }
        for t in tasks
    ]


@router.post("")
async def create_task(body: dict, db: Session = Depends(get_db)):
    task_id = body.get("id", str(uuid.uuid4()))
    task = Task(
        id=task_id,
        title=body.get("title", "Untitled Task"),
        description=body.get("description", ""),
        project=body.get("project", ""),
        agent_id=body.get("agent_id", ""),
        status=body.get("status", "pending"),
        priority=body.get("priority", "medium"),
        created_at=datetime.datetime.utcnow(),
        updated_at=datetime.datetime.utcnow(),
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    event = Event(
        event_type="task.created",
        task_id=task_id,
        agent_id=task.agent_id,
        severity="info",
        message=f"Task '{task.title}' created",
        timestamp=datetime.datetime.utcnow(),
    )
    db.add(event)
    db.commit()

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "project": task.project,
        "agent_id": task.agent_id,
        "status": task.status,
        "priority": task.priority,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
    }


@router.put("/{task_id}")
async def update_task(task_id: str, body: dict, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    allowed = ("title", "description", "project", "agent_id", "status", "priority", "logs")
    for key in allowed:
        if key in body:
            setattr(task, key, body[key])

    task.updated_at = datetime.datetime.utcnow()
    if body.get("status") == "completed":
        task.completed_at = datetime.datetime.utcnow()

    db.commit()
    db.refresh(task)

    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "project": task.project,
        "agent_id": task.agent_id,
        "status": task.status,
        "priority": task.priority,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
    }


@router.get("/{task_id}")
async def get_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "project": task.project,
        "agent_id": task.agent_id,
        "status": task.status,
        "priority": task.priority,
        "logs": task.logs,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None,
    }
