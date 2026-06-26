"""
Core data cleaning engine for retail transaction CSV data.

Handles:
- transaction_id deduplication (within-batch and cross-batch)
- Numeric field validation and median-fill (sales_volume, retail_price, purchase_price)
- Text field cleaning (item_name, department): whitespace, special chars, mixed language
- Null value filling with sensible defaults
- Complete cleaning log generation
"""
import re
import uuid
import time
from datetime import datetime

import pandas as pd

from database import SessionLocal
from models import CleanTransaction, CleanLog


# ── Department standardization mapping ──────────────────────────────────────
DEPT_MAPPING = {
    "电子": "Electronics", "electronics": "Electronics",
    "服装": "Clothing", "clothing": "Clothing",
    "食品": "Food", "food": "Food",
    "家居": "Home", "home": "Home",
    "生鲜": "Fresh", "fresh": "Fresh",
    "日用品": "Daily", "daily": "Daily",
    "母婴": "Maternal", "maternal": "Maternal",
    "饮料": "Beverage", "beverage": "Beverage",
    "酒水": "Beverage",
    "洗护": "PersonalCare", "personalcare": "PersonalCare",
    "文具": "Stationery", "stationery": "Stationery",
    "玩具": "Toys", "toys": "Toys",
    "家电": "Appliances", "appliances": "Appliances",
    "洗化": "PersonalCare",
    "个护": "PersonalCare",
}


class DataCleaner:
    """Orchestrates the full cleaning pipeline for one CSV batch."""

    def __init__(self):
        self.counters = {}

    # ── Public API ──────────────────────────────────────────────────────────

    def clean_file(self, file_path: str, original_filename: str) -> dict:
        """
        Run the full cleaning pipeline on a CSV file.

        Args:
            file_path: Absolute path to the uploaded CSV.
            original_filename: User-facing original filename (for logs).

        Returns:
            Dict with all cleaning metrics (for API response).
        """
        start_time = time.time()
        batch_id = datetime.now().strftime("%Y%m%d%H%M%S") + "_" + uuid.uuid4().hex[:6]
        self.counters = {
            "batch_id": batch_id,
            "file_name": original_filename,
            "raw_count": 0,
            "cleaned_count": 0,
            "duplicate_count": 0,
            "null_count": 0,
            "invalid_numeric_count": 0,
            "invalid_text_count": 0,
            "duration_ms": 0,
            "status": "success",
            "error_message": None,
        }

        db = SessionLocal()
        try:
            # 1. Read CSV
            df = pd.read_csv(
                file_path,
                dtype=str,
                on_bad_lines="skip",
                engine="python",
            )
            # Normalize column names: strip whitespace, lowercase
            df.columns = df.columns.str.strip().str.lower()
            self.counters["raw_count"] = len(df)
            self.counters["null_count"] = int(df.isna().sum().sum())

            # 2. Clean transaction_id (global uniqueness)
            df, dup_count = self._clean_transaction_ids(df, db)
            self.counters["duplicate_count"] = dup_count

            # 3. Clean numeric columns
            num_invalid = 0
            for col in ["sales_volume", "retail_price", "purchase_price"]:
                if col in df.columns:
                    num_invalid += self._clean_numeric_column(df, col)
            self.counters["invalid_numeric_count"] = num_invalid

            # 4. Clean text columns
            text_invalid = 0
            if "item_name" in df.columns:
                text_invalid += self._clean_text_series(df, "item_name", "未知品类")
            if "department" in df.columns:
                text_invalid += self._clean_text_series(df, "department", "未知部门")
                # Apply department standardization mapping
                df["department"] = df["department"].apply(self._standardize_department)
            self.counters["invalid_text_count"] = text_invalid

            # 5. Drop rows where critical fields are still null after cleaning
            critical_cols = ["transaction_id", "sales_volume", "retail_price", "purchase_price"]
            existing_critical = [c for c in critical_cols if c in df.columns]
            if existing_critical:
                critical_null_mask = df[existing_critical].isna().any(axis=1)
                df_clean = df[~critical_null_mask].copy()
            else:
                df_clean = df.copy()

            self.counters["cleaned_count"] = len(df_clean)

            # 6. Bulk insert cleaned rows
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            records = []
            for _, row in df_clean.iterrows():
                records.append(
                    CleanTransaction(
                        transaction_id=str(row.get("transaction_id", "")),
                        item_name=str(row.get("item_name", "未知品类")),
                        department=str(row.get("department", "未知部门")),
                        sales_volume=float(row.get("sales_volume", 1)),
                        retail_price=float(row.get("retail_price", 1)),
                        purchase_price=float(row.get("purchase_price", 1)),
                        batch_id=batch_id,
                        created_at=now,
                    )
                )
            if records:
                db.add_all(records)

            # 7. Write cleaning log
            duration_ms = int((time.time() - start_time) * 1000)
            self.counters["duration_ms"] = duration_ms

            log = CleanLog(
                batch_id=batch_id,
                file_name=original_filename,
                raw_count=self.counters["raw_count"],
                cleaned_count=self.counters["cleaned_count"],
                duplicate_count=self.counters["duplicate_count"],
                null_count=self.counters["null_count"],
                invalid_numeric_count=self.counters["invalid_numeric_count"],
                invalid_text_count=self.counters["invalid_text_count"],
                duration_ms=duration_ms,
                status="success",
                created_at=now,
            )
            db.add(log)
            db.commit()

            return dict(self.counters)

        except Exception as e:
            db.rollback()
            duration_ms = int((time.time() - start_time) * 1000)
            self.counters["duration_ms"] = duration_ms
            self.counters["status"] = "failed"
            self.counters["error_message"] = str(e)
            # Try to write a failed log entry
            try:
                log = CleanLog(
                    batch_id=batch_id,
                    file_name=original_filename,
                    raw_count=self.counters.get("raw_count", 0),
                    cleaned_count=0,
                    duplicate_count=self.counters.get("duplicate_count", 0),
                    null_count=self.counters.get("null_count", 0),
                    invalid_numeric_count=self.counters.get("invalid_numeric_count", 0),
                    invalid_text_count=self.counters.get("invalid_text_count", 0),
                    duration_ms=duration_ms,
                    status="failed",
                    error_message=str(e),
                    created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
                db.add(log)
                db.commit()
            except Exception:
                db.rollback()
            raise
        finally:
            db.close()

    # ── transaction_id cleaning ─────────────────────────────────────────────

    def _clean_transaction_ids(self, df: pd.DataFrame, db) -> tuple:
        """
        Ensure every transaction_id is globally unique and non-null.

        - Null/empty ids → generate TXN_<uuid>
        - Within-batch duplicates → keep first, regenerate others
        - Cross-batch duplicates (exist in DB) → regenerate

        Returns:
            (modified_df, duplicate_count)
        """
        # Fetch all existing IDs from DB for cross-batch dedup
        existing_ids: set = set()
        try:
            result = db.query(CleanTransaction.transaction_id).all()
            existing_ids = {row[0] for row in result}
        except Exception:
            pass  # Table may not exist yet on first run

        seen: set = set()
        duplicate_count = 0
        new_ids = []

        for value in df["transaction_id"]:
            # Normalize: None / NaN / empty / whitespace
            if pd.isna(value) or str(value).strip() == "":
                new_id = self._generate_txn_id()
                while new_id in seen or new_id in existing_ids:
                    new_id = self._generate_txn_id()
                seen.add(new_id)
                new_ids.append(new_id)
                duplicate_count += 1  # count null as anomaly
                continue

            val = str(value).strip()

            # Within-batch duplicate or cross-batch duplicate
            if val in seen or val in existing_ids:
                new_id = self._generate_txn_id()
                while new_id in seen or new_id in existing_ids:
                    new_id = self._generate_txn_id()
                seen.add(new_id)
                new_ids.append(new_id)
                duplicate_count += 1
            else:
                seen.add(val)
                new_ids.append(val)

        df["transaction_id"] = new_ids
        return df, duplicate_count

    @staticmethod
    def _generate_txn_id() -> str:
        """Generate a unique transaction ID."""
        return f"TXN_{uuid.uuid4().hex[:12].upper()}"

    # ── Numeric cleaning ────────────────────────────────────────────────────

    def _clean_numeric_column(self, df: pd.DataFrame, col: str) -> int:
        """
        Convert column to numeric, fix invalid values with median.

        Invalid = NaN after conversion, or <= 0.
        Fill strategy: median of valid values (> 0), fallback to 1.

        Returns:
            Count of invalid values found.
        """
        # Convert to numeric, coercing errors to NaN
        numeric = pd.to_numeric(df[col], errors="coerce")

        # Count invalid: NaN or <= 0
        invalid_mask = numeric.isna() | (numeric <= 0)
        invalid_count = int(invalid_mask.sum())

        # Compute median from valid values (> 0)
        valid_values = numeric[(numeric > 0) & numeric.notna()]
        if len(valid_values) > 0:
            fill_value = valid_values.median()
        else:
            fill_value = 1.0  # fallback when all values are invalid

        # Fill
        numeric = numeric.fillna(fill_value)
        numeric.loc[numeric <= 0] = fill_value

        # sales_volume should be integer
        if col == "sales_volume":
            numeric = numeric.round(0)

        df[col] = numeric
        return invalid_count

    # ── Text cleaning ───────────────────────────────────────────────────────

    def _clean_text_series(self, df: pd.DataFrame, col: str, default: str) -> int:
        """
        Clean a text column in-place. Returns count of values that needed fixing.

        Cleaning steps per value:
        1. Null/empty → fill with default
        2. Strip + collapse whitespace
        3. Remove special characters (keep Chinese, English, digits, spaces)
        4. Resolve mixed Chinese-English (keep dominant language)
        5. If result empty → fill with default
        """
        invalid_count = 0
        cleaned = []

        for value in df[col]:
            val, was_modified = self._clean_single_text(value, default)
            if was_modified:
                invalid_count += 1
            cleaned.append(val)

        df[col] = cleaned
        return invalid_count

    def _clean_single_text(self, value, default: str) -> tuple:
        """
        Clean a single text value. Returns (cleaned_value, was_modified).
        """
        was_modified = False

        # Handle null / NaN
        if pd.isna(value) or str(value).strip() == "":
            return default, True

        s = str(value)

        # Step 1: Strip + collapse whitespace
        original = s
        s = s.strip()
        s = re.sub(r"\s+", " ", s)
        if s != original:
            was_modified = True

        # Step 2: Remove special characters (keep Chinese, English, digits, spaces)
        original = s
        s = re.sub(r"[^a-zA-Z0-9一-龥 ]", "", s)
        s = re.sub(r"\s+", " ", s).strip()
        if s != original:
            was_modified = True

        if s == "":
            return default, True

        # Step 3: Resolve mixed Chinese-English (prefer dominant language)
        chinese_chars = "".join(re.findall(r"[一-龥]", s))
        english_chars = "".join(re.findall(r"[a-zA-Z]", s))

        if chinese_chars and english_chars:
            was_modified = True
            if len(chinese_chars) >= len(english_chars):
                # Keep Chinese + digits + spaces, remove English
                s = re.sub(r"[a-zA-Z]", "", s)
            else:
                # Keep English + digits + spaces, remove Chinese
                s = re.sub(r"[一-龥]", "", s)
            # Re-normalize whitespace
            s = re.sub(r"\s+", " ", s).strip()

        if s == "":
            return default, True

        return s, was_modified

    # ── Department standardization ──────────────────────────────────────────

    @staticmethod
    def _standardize_department(value: str) -> str:
        """Map known department names to standard English labels."""
        if not value or value in ("未知部门",):
            return value
        lower = value.lower().strip()
        return DEPT_MAPPING.get(lower, value)
