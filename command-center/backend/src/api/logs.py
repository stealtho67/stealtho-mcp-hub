from typing import Optional

from fastapi import APIRouter, Depends, Query

from src.services import log_service

router = APIRouter(prefix="/api/logs", tags=["Logs"])


@router.get("")
async def list_logs(
    source: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    agent: Optional[str] = Query(None),
    server: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    return log_service.get_logs(
        source=source,
        severity=severity,
        agent=agent,
        server=server,
        limit=limit,
        offset=offset,
    )
