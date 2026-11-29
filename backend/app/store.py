"""In-memory analysis store — Phase 2: PDF Processing.

This module defines the singleton in-memory store for all uploaded paper
metadata. It is the ONLY permitted module-level mutable object (Rule PY-06).

The store holds PaperRecord objects keyed by paper_id. This is appropriate
for single-user local use; no database is required or desired.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class PaperRecord:
    """Full in-memory record for an uploaded paper or text input.

    Attributes:
        paper_id: Unique UUID for this paper.
        filename: Original filename or title.
        title: Title from PDF metadata or user input.
        raw_text: Unmodified text.
        clean_text: Text after TextCleaner normalization.
        page_count: Number of pages in the PDF (or 1 for text).
        word_count: Approximate word count.
        character_count: Character count of clean_text.
        upload_timestamp: UTC datetime when stored.
        status: Current processing state ('Queued', 'Processing', 'Completed', 'Failed').
        progress_percentage: Progress indicator (0 to 100).
        current_stage: Human readable processing stage string.
        input_type: 'pdf' or 'text'.
        file_size_bytes: Size of input file/text in bytes.
        pages: List of per-page text and layout records for full page-awareness.
        document_stats: DocumentProcessingStats object with coverage metrics.
    """

    paper_id: str
    filename: str
    title: str
    raw_text: str
    clean_text: str
    page_count: int
    word_count: int
    character_count: int
    upload_timestamp: datetime = field(default_factory=datetime.utcnow)
    status: str = "Completed"
    progress_percentage: int = 100
    current_stage: str = "Completed"
    input_type: str = "pdf"
    file_size_bytes: int = 0
    pages: list[dict] = field(default_factory=list)
    document_stats: Any = None


# Module-level singleton store — the only permitted mutable globals (Rule PY-06)
paper_store: dict[str, PaperRecord] = {}
analysis_store: dict[str, Any] = {}
comparison_store: dict[str, Any] = {}
status_store: dict[str, Any] = {}
history_store: dict[str, list[Any]] = {}
# Phase 6 & Master Intelligence caches
architecture_store: dict[str, Any] = {}
conclusion_store: dict[str, Any] = {}
rag_store: dict[str, Any] = {}
