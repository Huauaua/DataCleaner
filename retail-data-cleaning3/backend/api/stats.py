"""Stats endpoint: aggregate statistics for the dashboard chart."""
from fastapi import APIRouter

from database import SessionLocal
from models import CleanLog
from schemas import StatsOut, LogOut

router = APIRouter()


@router.get("/stats", response_model=StatsOut)
def get_stats():
    """Get aggregate cleaning stats and recent logs for chart rendering."""
    db = SessionLocal()
    try:
        total_batches = db.query(CleanLog).count()

        # Aggregate sums
        from sqlalchemy import func
        aggregates = db.query(
            func.coalesce(func.sum(CleanLog.raw_count), 0).label("total_raw"),
            func.coalesce(func.sum(CleanLog.cleaned_count), 0).label("total_cleaned"),
        ).first()

        total_raw = aggregates.total_raw if aggregates else 0
        total_cleaned = aggregates.total_cleaned if aggregates else 0

        # Last 10 logs for chart
        recent = (
            db.query(CleanLog)
            .order_by(CleanLog.id.desc())
            .limit(10)
            .all()
        )
        recent_logs = [LogOut.model_validate(log) for log in reversed(recent)]

        return StatsOut(
            total_batches=total_batches,
            total_raw=total_raw,
            total_cleaned=total_cleaned,
            recent_logs=recent_logs,
        )
    finally:
        db.close()
