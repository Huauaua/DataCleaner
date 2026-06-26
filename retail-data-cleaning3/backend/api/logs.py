"""Logs endpoint: query cleaning log history."""
from fastapi import APIRouter, HTTPException

from database import SessionLocal
from models import CleanLog
from schemas import LogOut

router = APIRouter()


@router.get("/logs", response_model=list[LogOut])
def get_logs():
    """Get the last 50 cleaning logs, newest first."""
    db = SessionLocal()
    try:
        logs = (
            db.query(CleanLog)
            .order_by(CleanLog.id.desc())
            .limit(50)
            .all()
        )
        return [LogOut.model_validate(log) for log in logs]
    finally:
        db.close()


@router.get("/logs/{batch_id}", response_model=LogOut)
def get_log_detail(batch_id: str):
    """Get a single cleaning log by batch_id."""
    db = SessionLocal()
    try:
        log = db.query(CleanLog).filter(CleanLog.batch_id == batch_id).first()
        if not log:
            raise HTTPException(status_code=404, detail="批次不存在")
        return LogOut.model_validate(log)
    finally:
        db.close()
