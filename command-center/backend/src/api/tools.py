from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.db.models import McpServer, McpTool

router = APIRouter(prefix="/api/tools", tags=["Tools"])


@router.get("")
async def list_tools(
    server_id: Optional[str] = Query(None, alias="server"),
    risk_level: Optional[str] = Query(None, alias="risk"),
    search: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(McpTool)

    if server_id:
        query = query.filter(McpTool.server_id == server_id)
    if risk_level:
        query = query.filter(McpTool.risk_level == risk_level)
    if search:
        term = f"%{search}%"
        query = query.filter(McpTool.name.ilike(term) | McpTool.description.ilike(term))

    total = query.count()
    tools = query.offset(offset).limit(limit).all()

    server_names = {}
    servers = db.query(McpServer).all()
    for s in servers:
        server_names[s.id] = s.name

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "entries": [
            {
                "id": t.id,
                "name": t.name,
                "server_id": t.server_id,
                "server_name": server_names.get(t.server_id, t.server_id),
                "description": t.description,
                "risk_level": t.risk_level,
                "requires_approval": t.risk_level in ("high", "critical"),
            }
            for t in tools
        ],
    }
