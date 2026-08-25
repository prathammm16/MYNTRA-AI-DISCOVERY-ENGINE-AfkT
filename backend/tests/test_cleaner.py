from app.services.cleaner_service import CleanerService
from app.models.evidence import RawEvidence


def test_text_normalization_and_whitespace():
    raw_dirty = "  \ufeffSaved   multiple   kurtas  \n\n on myntra.   "
    cleaned = CleanerService.normalize_text(raw_dirty)
    assert cleaned == "Saved multiple kurtas on myntra."


def test_sha256_deduplication():
    t1 = "Saved three shirts on Myntra."
    t2 = "  saved three shirts on myntra.  "
    h1 = CleanerService.compute_sha256(t1)
    h2 = CleanerService.compute_sha256(t2)
    assert h1 == h2


def test_duplicate_detection_logic():
    raw1 = RawEvidence(
        dataset_id="d1",
        source_platform="reddit",
        source_url="https://reddit.com/1",
        raw_text="Identical review text here."
    )
    raw2 = RawEvidence(
        dataset_id="d1",
        source_platform="play_store",
        source_url="https://play.google.com/2",
        raw_text="Identical review text here."
    )
    norms = CleanerService.process_raw_records([raw1, raw2], existing_hashes=set())
    assert len(norms) == 2
    assert norms[0].is_duplicate is False
    assert norms[1].is_duplicate is True
