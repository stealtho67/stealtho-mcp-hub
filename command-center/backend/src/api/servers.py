from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.services import mcp_service

router = APIRouter(prefix="/api/servers", tags=["Servers"])


@router.get("")
async def list_servers(db: Session = Depends(get_db)):
    mcp_service.sync_servers(db)
    return mcp_service.get_servers(db)


@router.get("/{server_id}/tools")
async def get_server_tools(server_id: str, db: Session = Depends(get_db)):
    mcp_service.sync_servers(db)
    tools = mcp_service.get_server_tools(db, server_id)
    return {"server_id": server_id, "tools": tools}


@router.post("/{server_id}/restart")
async def restart_server(server_id: str):
    result = mcp_service.restart_server(server_id)
    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["message"])
    return result
