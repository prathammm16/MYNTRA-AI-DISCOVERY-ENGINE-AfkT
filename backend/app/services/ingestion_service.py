import csv
import io
import re
from datetime import datetime, date
from typing import Dict, Any, List, Optional
from dateutil import parser as date_parser
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.dataset import Dataset
from app.models.evidence import RawEvidence
from app.core.exceptions import ValidationException
from app.core.logging import logger


class IngestionService:
    """Handles parsing, validation, and immutable storage of raw public evidence."""

    REQUIRED_COLUMNS = {"source", "source_url", "source_date", "text"}
    FORBIDDEN_URL_SCHEMES = ("javascript:", "data:", "vbscript:", "file:")

    @classmethod
    def sanitize_text(cls, text: str) -> str:
        """Sanitize text against CSV injection and control characters."""
        if not text:
            return ""
        text = text.strip()
        # Escape spreadsheet formula triggers
        if text.startswith(("=", "+", "-", "@", "\t", "\r")):
            text = "'" + text
        return text

    @classmethod
    def sanitize_url(cls, url: str) -> str:
        """Validate and sanitize URL."""
        if not url:
            return "https://unavailable.source"
        url = url.strip()
        lower_url = url.lower()
        for forbidden in cls.FORBIDDEN_URL_SCHEMES:
            if lower_url.startswith(forbidden):
                return "https://unavailable.source"
        if not (lower_url.startswith("http://") or lower_url.startswith("https://")):
            url = "https://" + url
        return url

    @classmethod
    def parse_date(cls, date_str: Optional[str]) -> Optional[date]:
        """Safely parse date strings into Python date objects, ignoring future dates."""
        if not date_str or not date_str.strip():
            return None
        try:
            parsed = date_parser.parse(date_str.strip())
            d = parsed.date()
            if d > date.today():
                logger.warning(f"Future date '{date_str}' detected; resetting to current date.")
                return date.today()
            return d
        except Exception:
            logger.warning(f"Could not parse date string '{date_str}'; setting to null.")
            return None

    @classmethod
    async def ingest_csv_content(
        cls,
        csv_content: str,
        dataset_name: str,
        db: AsyncSession,
        is_demo: bool = False,
        description: Optional[str] = None
    ) -> Dataset:
        """Parse raw CSV string, validate records, and persist to raw_evidence."""
        if not csv_content or not csv_content.strip():
            raise ValidationException("Uploaded CSV content is empty.")

        # Read CSV using standard reader
        f = io.StringIO(csv_content.strip())
        reader = csv.DictReader(f)
        
        if not reader.fieldnames:
            raise ValidationException("CSV file has no headers.")

        headers = {h.strip().lower() for h in reader.fieldnames if h}
        missing = cls.REQUIRED_COLUMNS - headers
        if missing:
            raise ValidationException(
                f"Missing required columns: {', '.join(missing)}. Required columns are: {', '.join(cls.REQUIRED_COLUMNS)}."
            )

        # Normalize header keys in rows
        raw_rows = list(reader)
        if not raw_rows:
            raise ValidationException("CSV file contains no data rows.")

        source_types = set()
        raw_evidence_list: List[RawEvidence] = []

        # Create Dataset record
        dataset = Dataset(
            name=dataset_name,
            source_types=[],
            description=description or f"Ingested on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            is_demo=is_demo,
            total_records=0,
            processed_records=0,
            relevant_records=0,
            status="PENDING"
        )
        db.add(dataset)
        await db.flush()

        for idx, row in enumerate(raw_rows):
            normalized_row = {k.strip().lower(): v for k, v in row.items() if k}
            
            raw_text = normalized_row.get("text", "")
            if not raw_text or not raw_text.strip():
                continue  # Skip empty text rows

            source_platform = normalized_row.get("source", "public_forum").strip().lower()
            source_types.add(source_platform)
            
            source_url = cls.sanitize_url(normalized_row.get("source_url", ""))
            source_date = cls.parse_date(normalized_row.get("source_date"))
            sanitized_text = cls.sanitize_text(raw_text)
            
            rating_val = None
            if normalized_row.get("rating"):
                try:
                    rating_val = float(normalized_row["rating"])
                except ValueError:
                    rating_val = None

            raw_item = RawEvidence(
                dataset_id=dataset.id,
                source_platform=source_platform,
                source_id=normalized_row.get("source_id") or f"src_{idx+1}",
                source_url=source_url,
                source_date=source_date,
                collection_date=date.today(),
                raw_text=sanitized_text,
                rating=rating_val,
                category=normalized_row.get("category", "").strip() or None,
                author=normalized_row.get("author", "").strip() or None,
                metadata_json={},
                is_demo=is_demo
            )
            raw_evidence_list.append(raw_item)
            db.add(raw_item)

        if not raw_evidence_list:
            raise ValidationException("No valid records found after validating text column.")

        dataset.total_records = len(raw_evidence_list)
        dataset.source_types = list(source_types)
        await db.commit()
        await db.refresh(dataset)

        logger.info(f"Successfully ingested {dataset.total_records} records into dataset '{dataset.name}' (ID: {dataset.id}).")
        return dataset
