"""SQLAlchemy ORM models for cleaned transactions and cleaning logs."""
from sqlalchemy import Column, Integer, String, Float, Text

from database import Base


class CleanTransaction(Base):
    """Stores every cleaned transaction row. transaction_id is globally unique."""

    __tablename__ = "clean_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(String(100), nullable=False, unique=True, index=True)
    item_name = Column(String(500), nullable=False)
    department = Column(String(200), nullable=False)
    sales_volume = Column(Float, nullable=False)
    retail_price = Column(Float, nullable=False)
    purchase_price = Column(Float, nullable=False)
    batch_id = Column(String(50), nullable=False, index=True)
    created_at = Column(String(30), nullable=False)


class CleanLog(Base):
    """One row per upload batch — records all cleaning metrics."""

    __tablename__ = "clean_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    batch_id = Column(String(50), nullable=False, unique=True)
    file_name = Column(String(500), nullable=False)
    raw_count = Column(Integer, default=0)
    cleaned_count = Column(Integer, default=0)
    duplicate_count = Column(Integer, default=0)
    null_count = Column(Integer, default=0)
    invalid_numeric_count = Column(Integer, default=0)
    invalid_text_count = Column(Integer, default=0)
    duration_ms = Column(Integer, default=0)
    status = Column(String(20), default="processing")
    error_message = Column(Text, nullable=True)
    created_at = Column(String(30), nullable=False)
