"""Upload endpoint: receive CSV, trigger cleaning, return result."""
import os
import re
import shutil

from fastapi import APIRouter, UploadFile, File, HTTPException

from cleaner import DataCleaner
from config import UPLOAD_DIR
from schemas import UploadResponse

router = APIRouter()


def _sanitize_filename(name: str) -> str:
    """Remove potentially dangerous characters from uploaded filename."""
    return re.sub(r"[^\w\.\-一-龥]", "_", name)


@router.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """Upload a CSV file, run the cleaning pipeline, and persist results."""
    # Validate file extension
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="只支持 CSV 文件格式")

    safe_name = _sanitize_filename(file.filename)
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Use a temporary name to avoid collision, cleaner assigns batch_id
    file_path = os.path.join(UPLOAD_DIR, f"upload_{safe_name}")

    try:
        # Save uploaded file to disk
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Run cleaning pipeline
        cleaner = DataCleaner()
        result = cleaner.clean_file(file_path, file.filename)

        return UploadResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"数据清洗失败: {str(e)}",
        )
    finally:
        # Clean up the uploaded file from disk (data is in DB)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass
