"""Data endpoint: query cleaned transactions with pagination."""
from fastapi import APIRouter, Query

from database import SessionLocal
from models import CleanTransaction
from schemas import PaginatedDataOut, CleanDataOut

router = APIRouter()


@router.get("/data", response_model=PaginatedDataOut)
def get_data(
    batch_id: str = Query(None, description="Filter by batch ID"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
):
    """Get paginated cleaned transaction data, optionally filtered by batch."""
    db = SessionLocal()
    try:
        query = db.query(CleanTransaction)

        if batch_id:
            query = query.filter(CleanTransaction.batch_id == batch_id)

        total = query.count()
        offset = (page - 1) * per_page
        rows = (
            query.order_by(CleanTransaction.id.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        data = [CleanDataOut.model_validate(row) for row in rows]

        return PaginatedDataOut(
            total=total,
            page=page,
            per_page=per_page,
            data=data,
        )
    finally:
        db.close()
