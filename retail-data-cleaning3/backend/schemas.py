"""Pydantic schemas for request/response serialization."""
from typing import Optional
from pydantic import BaseModel


class CleanDataOut(BaseModel):
    """Single cleaned transaction row."""
    id: int
    transaction_id: str
    item_name: str
    department: str
    sales_volume: float
    retail_price: float
    purchase_price: float
    batch_id: str
    created_at: str

    class Config:
        from_attributes = True


class PaginatedDataOut(BaseModel):
    """Paginated response for /api/data."""
    total: int
    page: int
    per_page: int
    data: list[CleanDataOut]


class LogOut(BaseModel):
    """Single cleaning log row."""
    id: int
    batch_id: str
    file_name: str
    raw_count: int
    cleaned_count: int
    duplicate_count: int
    null_count: int
    invalid_numeric_count: int
    invalid_text_count: int
    duration_ms: int
    status: str
    error_message: Optional[str] = None
    created_at: str

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    """Response after successful CSV upload and cleaning."""
    batch_id: str
    file_name: str
    raw_count: int
    cleaned_count: int
    duplicate_count: int
    null_count: int
    invalid_numeric_count: int
    invalid_text_count: int
    duration_ms: int
    status: str


class StatsOut(BaseModel):
    """Aggregated statistics for the dashboard chart."""
    total_batches: int
    total_raw: int
    total_cleaned: int
    recent_logs: list[LogOut]
