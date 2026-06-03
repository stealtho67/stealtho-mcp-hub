import datetime
import json
from pathlib import Path
from typing import List, Optional

from sqlalchemy.orm import Session

from src.db.models import Agent, Event

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
AGENT_OUTPUTS_DIR = WORKSPACE_ROOT / "agent-outputs"


def _discover_agents_from_filesystem() -> List[dict]:
    discovered = []
    if not AGENT_OUTPUTS_DIR.exists():
        return discovered
    for agent_dir in sorted(AGENT_OUTPUTS_DIR.iterdir()):
        if not agent_dir.is_dir():
            continue
        status_file = agent_dir / "status.json"
        if status_file.exists():
            try:
                data = json.loads(status_file.read_text(encoding="utf-8"))
                data["agent_id"] = data.get("agent_id", agent_dir.name)
                discovered.append(data)
            except (json.JSONDecodeError, OSError):
                pass
    return discovered


def sync_agents_from_filesystem(db: Session):
    discovered = _discover_agents_from_filesystem()
    for agent_data in discovered:
        agent_id = agent_data["agent_id"]
        existing = db.query(Agent).filter(Agent.id == agent_id).first()
        if existing:
            existing.status = agent_data.get("status", existing.status)
            existing.current_task = agent_data.get("current_task", existing.current_task)
            existing.current_project = agent_data.get("current_project", existing.current_project)
            existing.last_seen = datetime.datetime.utcnow()
            existing.health_status = agent_data.get("health_status", existing.health_status)
        else:
            agent = Agent(
                id=agent_id,
                name=agent_data.get("name", agent_id),
                display_name=agent_data.get("display_name", agent_data.get("name", agent_id)),
                role=agent_data.get("role", ""),
                purpose=agent_data.get("purpose", ""),
                status=agent_data.get("status", "idle"),
                current_task=agent_data.get("current_task", ""),
                current_project=agent_data.get("current_project", ""),
                output_folder=str(agent_dir) if "agent_dir" in dir() else str(agent_dir),
                health_status=agent_data.get("health_status", "unknown"),
                last_seen=datetime.datetime.utcnow(),
            )
            db.add(agent)
    db.commit()


def get_agents(db: Session) -> List[dict]:
    agents = db.query(Agent).all()
    result = []
    for a in agents:
        result.append({
            "id": a.id,
            "name": a.name,
            "display_name": a.display_name,
            "role": a.role,
            "purpose": a.purpose,
            "status": a.status,
            "current_task": a.current_task,
            "current_project": a.current_project,
            "last_seen": a.last_seen.isoformat() if a.last_seen else None,
            "health_status": a.health_status,
        })
    return result


def get_agent_detail(db: Session, agent_id: str) -> Optional[dict]:
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        return None
    recent_events = (
        db.query(Event)
        .filter(Event.agent_id == agent_id)
        .order_by(Event.timestamp.desc())
        .limit(20)
        .all()
    )
    return {
        "id": agent.id,
        "name": agent.name,
        "display_name": agent.display_name,
        "role": agent.role,
        "purpose": agent.purpose,
        "status": agent.status,
        "current_task": agent.current_task,
        "current_project": agent.current_project,
        "last_seen": agent.last_seen.isoformat() if agent.last_seen else None,
        "output_folder": agent.output_folder,
        "health_status": agent.health_status,
        "recent_events": [
            {
                "id": e.id,
                "event_type": e.event_type,
                "severity": e.severity,
                "message": e.message,
                "timestamp": e.timestamp.isoformat() if e.timestamp else None,
            }
            for e in recent_events
        ],
    }


def update_agent_status(db: Session, agent_id: str, status: str) -> Optional[dict]:
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        return None
    agent.status = status
    agent.last_seen = datetime.datetime.utcnow()
    db.commit()
    db.refresh(agent)
    return {
        "id": agent.id,
        "name": agent.name,
        "status": agent.status,
        "last_seen": agent.last_seen.isoformat() if agent.last_seen else None,
    }
