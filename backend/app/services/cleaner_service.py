import hashlib
import re
import unicodedata
from typing import Dict, Any, List, Set
from app.models.evidence import RawEvidence, NormalizedEvidence


class CleanerService:
    """Handles text normalization, SHA-256 deduplication, and cleaning without altering raw evidence."""

    @classmethod
    def normalize_text(cls, text: str) -> str:
        """Strip BOM, normalize unicode characters, and collapse excessive whitespace."""
        if not text:
            return ""
        # Unicode normalization (NFKD)
        text = unicodedata.normalize("NFKD", text)
        # Remove zero-width spaces and control characters
        text = re.sub(r"[\u200B-\u200D\uFEFF]", "", text)
        # Replace multiple whitespace/newlines with single space
        text = re.sub(r"\s+", " ", text).strip()
        return text

    @classmethod
    def compute_sha256(cls, text: str) -> str:
        """Compute deterministic SHA-256 hash of normalized text."""
        normalized = text.lower().strip()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    @classmethod
    def process_raw_records(
        cls,
        raw_records: List[RawEvidence],
        existing_hashes: Set[str]
    ) -> List[NormalizedEvidence]:
        """Normalize raw evidence records and detect duplicates."""
        normalized_list: List[NormalizedEvidence] = []
        seen_hashes = set(existing_hashes)

        for raw in raw_records:
            cleaned = cls.normalize_text(raw.raw_text)
            text_hash = cls.compute_sha256(cleaned)
            
            is_dup = text_hash in seen_hashes
            seen_hashes.add(text_hash)

            norm = NormalizedEvidence(
                raw_evidence_id=raw.id,
                dataset_id=raw.dataset_id,
                normalized_text=cleaned,
                text_hash=text_hash,
                is_duplicate=is_dup,
                relevance_label="UNCLEAR",
                relevance_confidence=0.0,
                relevance_reasoning=None,
                language="en"
            )
            normalized_list.append(norm)

        return normalized_list
