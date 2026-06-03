from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.services import agent_service

router = APIRouter(prefix="/api/agents", tags=["Agents"])


@router.get("")
async def list_agents(db: Session = Depends(get_db)):
    agent_service.sync_agents_from_filesystem(db)
    return agent_service.get_agents(db)


@router.get("/{agent_id}")
async def get_agent(agent_id: str, db: Session = Depends(get_db)):
    agent = agent_service.get_agent_detail(db, agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.put("/{agent_id}/status")
async def update_agent_status(agent_id: str, body: dict, db: Session = Depends(get_db)):
    status = body.get("status")
    if not status:
        raise HTTPException(status_code=400, detail="status field required")
    result = agent_service.update_agent_status(db, agent_id, status)
    if not result:
        raise HTTPException(status_code=404, detail="Agent not found")
    return result
