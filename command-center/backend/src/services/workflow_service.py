import datetime
import json
from typing import List, Optional

from sqlalchemy.orm import Session

from src.db.models import Workflow, WorkflowStep, Event


def create_workflow(db: Session, data: dict) -> dict:
    import uuid
    workflow_id = data.get("id", str(uuid.uuid4()))
    steps_data = data.get("steps", [])
    workflow = Workflow(
        id=workflow_id,
        name=data.get("name", "Unnamed Workflow"),
        description=data.get("description", ""),
        steps_json=json.dumps(steps_data),
        status="draft",
        current_step=0,
        assigned_agents=json.dumps(data.get("assigned_agents", [])),
        created_at=datetime.datetime.utcnow(),
        updated_at=datetime.datetime.utcnow(),
    )
    db.add(workflow)
    db.flush()

    for i, step_data in enumerate(steps_data):
        step = WorkflowStep(
            workflow_id=workflow_id,
            step_number=i + 1,
            name=step_data.get("name", f"Step {i + 1}"),
            agent_id=step_data.get("agent_id", ""),
            tool_name=step_data.get("tool_name", ""),
            status="pending",
        )
        db.add(step)
    db.commit()

    _record_event(db, "workflow.created", workflow_id=workflow_id, severity="info",
                  message=f"Workflow '{workflow.name}' created")
    return get_workflow_detail(db, workflow_id)


def get_workflows(db: Session) -> List[dict]:
    workflows = db.query(Workflow).order_by(Workflow.created_at.desc()).all()
    return [
        {
            "id": w.id,
            "name": w.name,
            "description": w.description,
            "status": w.status,
            "current_step": w.current_step,
            "step_count": len(w.steps) if w.steps else 0,
            "created_at": w.created_at.isoformat() if w.created_at else None,
            "updated_at": w.updated_at.isoformat() if w.updated_at else None,
        }
        for w in workflows
    ]


def get_workflow_detail(db: Session, workflow_id: str) -> Optional[dict]:
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        return None
    return {
        "id": workflow.id,
        "name": workflow.name,
        "description": workflow.description,
        "steps_json": workflow.steps_json,
        "status": workflow.status,
        "current_step": workflow.current_step,
        "assigned_agents": workflow.assigned_agents,
        "created_at": workflow.created_at.isoformat() if workflow.created_at else None,
        "updated_at": workflow.updated_at.isoformat() if workflow.updated_at else None,
        "steps": [
            {
                "id": s.id,
                "step_number": s.step_number,
                "name": s.name,
                "agent_id": s.agent_id,
                "tool_name": s.tool_name,
                "status": s.status,
                "output": s.output,
                "started_at": s.started_at.isoformat() if s.started_at else None,
                "completed_at": s.completed_at.isoformat() if s.completed_at else None,
            }
            for s in (workflow.steps or [])
        ],
    }


def start_workflow(db: Session, workflow_id: str) -> Optional[dict]:
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        return None
    workflow.status = "running"
    workflow.current_step = 1
    workflow.updated_at = datetime.datetime.utcnow()

    if workflow.steps:
        first_step = workflow.steps[0]
        first_step.status = "in_progress"
        first_step.started_at = datetime.datetime.utcnow()

    db.commit()
    _record_event(db, "workflow.started", workflow_id=workflow_id, severity="info",
                  message=f"Workflow '{workflow.name}' started")
    return get_workflow_detail(db, workflow_id)


def advance_workflow_step(db: Session, workflow_id: str, step_id: int, status: str, output: str = "") -> Optional[dict]:
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        return None

    step = db.query(WorkflowStep).filter(
        WorkflowStep.id == step_id,
        WorkflowStep.workflow_id == workflow_id,
    ).first()
    if not step:
        return None

    step.status = status
    step.output = output
    if status == "completed":
        step.completed_at = datetime.datetime.utcnow()
        workflow.current_step = step.step_number + 1
        if workflow.current_step > len(workflow.steps):
            workflow.status = "completed"
        else:
            next_step = workflow.steps[step.step_number]
            next_step.status = "in_progress"
            next_step.started_at = datetime.datetime.utcnow()
    elif status == "failed":
        workflow.status = "failed"

    workflow.updated_at = datetime.datetime.utcnow()
    db.commit()

    _record_event(db, f"workflow.step.{status}", workflow_id=workflow_id, severity="info",
                  message=f"Step '{step.name}' {status}")
    return get_workflow_detail(db, workflow_id)


def _record_event(db: Session, event_type: str, workflow_id: str = None,
                  agent_id: str = None, severity: str = "info", message: str = ""):
    event = Event(
        event_type=event_type,
        agent_id=agent_id,
        workflow_id=workflow_id,
        severity=severity,
        message=message,
        timestamp=datetime.datetime.utcnow(),
    )
    db.add(event)
    db.commit()
