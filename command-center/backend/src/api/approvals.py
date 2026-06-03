from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.services import approval_service

router = APIRouter(prefix="/api/approvals", tags=["Approvals"])


@router.get("")
async def list_approvals(
    pending_only: bool = Query(True, alias="pending"),
    db: Session = Depends(get_db),
):
    if pending_only:
        return approval_service.get_pending_approvals(db)
    return approval_service.get_all_approvals(db)


@router.post("")
async def create_approval(body: dict, db: Session = Depends(get_db)):
    return approval_service.create_approval(db, body)


@router.post("/{approval_id}/approve")
async def approve_approval(approval_id: str, db: Session = Depends(get_db)):
    result = approval_service.approve_approval(db, approval_id)
    if not result:
        raise HTTPException(status_code=404, detail="Approval not found")
    return result


@router.post("/{approval_id}/deny")
async def deny_approval(approval_id: str, db: Session = Depends(get_db)):
    result = approval_service.deny_approval(db, approval_id)
    if not result:
        raise HTTPException(status_code=404, detail="Approval not found")
    return result
