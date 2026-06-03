import datetime
import json
from pathlib import Path
from typing import List, Optional

from sqlalchemy.orm import Session

from src.db.models import Approval, Event

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
APPROVALS_DIR = WORKSPACE_ROOT / "approvals"


def _scan_file_approvals() -> List[dict]:
    file_approvals = []
    if not APPROVALS_DIR.exists():
        return file_approvals
    for f in sorted(APPROVALS_DIR.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data["_source_file"] = str(f)
                file_approvals.append(data)
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        item["_source_file"] = str(f)
                        file_approvals.append(item)
        except (json.JSONDecodeError, OSError):
            pass
    return file_approvals


def create_approval(db: Session, data: dict) -> dict:
    import uuid
    approval_id = data.get("id", str(uuid.uuid4()))
    approval = Approval(
        id=approval_id,
        requested_by=data.get("requested_by", "unknown"),
        action=data.get("action", ""),
        reason=data.get("reason", ""),
        risk_level=data.get("risk_level", "low"),
        affected_files=json.dumps(data.get("affected_files", [])),
        status="pending",
        created_at=datetime.datetime.utcnow(),
    )
    db.add(approval)
    db.commit()

    _record_event(db, "approval.created", severity="info",
                  message=f"Approval request from {approval.requested_by}: {approval.action}")
    return _approval_to_dict(approval)


def get_pending_approvals(db: Session) -> List[dict]:
    db_approvals = (
        db.query(Approval)
        .filter(Approval.status == "pending")
        .order_by(Approval.created_at.desc())
        .all()
    )
    results = [_approval_to_dict(a) for a in db_approvals]

    file_approvals = _scan_file_approvals()
    for fa in file_approvals:
        if fa.get("status", "pending") == "pending":
            results.append({
                "id": fa.get("id", fa.get("_source_file", "")),
                "requested_by": fa.get("requested_by", "system"),
                "action": fa.get("action", ""),
                "reason": fa.get("reason", ""),
                "risk_level": fa.get("risk_level", "low"),
                "affected_files": fa.get("affected_files", []),
                "status": "pending",
                "created_at": fa.get("created_at", ""),
                "resolved_at": None,
                "_source": "file",
            })

    return results


def get_all_approvals(db: Session) -> List[dict]:
    approvals = db.query(Approval).order_by(Approval.created_at.desc()).all()
    return [_approval_to_dict(a) for a in approvals]


def approve_approval(db: Session, approval_id: str) -> Optional[dict]:
    approval = db.query(Approval).filter(Approval.id == approval_id).first()
    if not approval:
        return None
    approval.status = "approved"
    approval.resolved_at = datetime.datetime.utcnow()
    db.commit()

    _record_event(db, "approval.approved", severity="info",
                  message=f"Approval '{approval.action}' approved")
    return _approval_to_dict(approval)


def deny_approval(db: Session, approval_id: str) -> Optional[dict]:
    approval = db.query(Approval).filter(Approval.id == approval_id).first()
    if not approval:
        return None
    approval.status = "denied"
    approval.resolved_at = datetime.datetime.utcnow()
    db.commit()

    _record_event(db, "approval.denied", severity="warning",
                  message=f"Approval '{approval.action}' denied")
    return _approval_to_dict(approval)


def _approval_to_dict(approval: Approval) -> dict:
    affected = []
    try:
        affected = json.loads(approval.affected_files) if approval.affected_files else []
    except (json.JSONDecodeError, TypeError):
        affected = []
    return {
        "id": approval.id,
        "requested_by": approval.requested_by,
        "action": approval.action,
        "reason": approval.reason,
        "risk_level": approval.risk_level,
        "affected_files": affected,
        "status": approval.status,
        "created_at": approval.created_at.isoformat() if approval.created_at else None,
        "resolved_at": approval.resolved_at.isoformat() if approval.resolved_at else None,
    }


def _record_event(db: Session, event_type: str, severity: str = "info", message: str = ""):
    event = Event(
        event_type=event_type,
        severity=severity,
        message=message,
        timestamp=datetime.datetime.utcnow(),
    )
    db.add(event)
    db.commit()
