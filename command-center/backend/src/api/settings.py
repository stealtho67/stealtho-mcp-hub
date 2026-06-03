from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.db.database import get_db
from src.db.models import Setting

router = APIRouter(prefix="/api/settings", tags=["Settings"])


@router.get("")
async def get_settings(db: Session = Depends(get_db)):
    settings = db.query(Setting).all()
    return {s.key: s.value for s in settings}


@router.get("/{key}")
async def get_setting(key: str, db: Session = Depends(get_db)):
    setting = db.query(Setting).filter(Setting.key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")
    return {key: setting.value}


@router.put("/{key}")
async def update_setting(key: str, body: dict, db: Session = Depends(get_db)):
    value = body.get("value")
    if value is None:
        raise HTTPException(status_code=400, detail="value field required")

    setting = db.query(Setting).filter(Setting.key == key).first()
    if setting:
        setting.value = str(value)
    else:
        setting = Setting(key=key, value=str(value))
        db.add(setting)

    db.commit()
    return {key: str(value)}


@router.post("/batch")
async def batch_update(body: dict, db: Session = Depends(get_db)):
    updated = {}
    for key, value in body.items():
        setting = db.query(Setting).filter(Setting.key == key).first()
        if setting:
            setting.value = str(value)
        else:
            setting = Setting(key=key, value=str(value))
            db.add(setting)
        updated[key] = str(value)
    db.commit()
    return updated
