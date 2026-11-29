"""Pydantic data models for paper metadata — Phase 2: PDF Processing."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DocumentProcessingStats(BaseModel):
    """Document processing coverage statistics."""

    total_pages: int = Field(default=0, description="Total pages detected in the PDF.")
    processed_pages: int = Field(default=0, description="Number of pages successfully processed.")
    successful_text_pages: int = Field(default=0, description="Pages containing extractable text.")
    empty_text_pages: int = Field(default=0, description="Pages with no extractable text.")
    image_heavy_pages: int = Field(default=0, description="Pages containing figures or image graphics.")
    failed_pages: int = Field(default=0, description="Pages where extraction failed.")
    total_characters: int = Field(default=0, description="Total character count.")
    total_words: int = Field(default=0, description="Total word count.")
    total_sentences: int = Field(default=0, description="Total sentence count.")


class PaperMeta(BaseModel):
    """Metadata returned after a successful PDF upload or text submission.

    Attributes:
        paper_id: Unique UUID identifying the paper in the in-memory store.
        filename: Original filename supplied by the uploader or generated title.
        title: Title extracted from PDF metadata, user input, or 'Untitled'.
        page_count: Total number of pages in the PDF (or 1 for text input).
        word_count: Approximate word count derived from raw token split.
        character_count: Total character count of the cleaned text.
        upload_time: UTC timestamp of when the paper was uploaded.
        status: Current processing state ('Queued', 'Processing', 'Completed', 'Failed').
        progress_percentage: Progress indicator (0 to 100).
        current_stage: Human readable processing stage string.
        input_type: 'pdf' or 'text'.
        file_size_bytes: Size of input document in bytes.
        document_stats: Full coverage processing statistics.
    """

    paper_id: str
    filename: str
    title: str
    page_count: int
    word_count: int
    character_count: int
    upload_time: datetime
    status: str = "Completed"
    progress_percentage: int = 100
    current_stage: str = "Completed"
    input_type: str = "pdf"
    file_size_bytes: int = 0
    document_stats: Optional[DocumentProcessingStats] = None


class PaperSummary(BaseModel):
    """Lightweight summary used in the GET /api/papers list endpoint.

    Attributes:
        paper_id: Unique UUID for the paper.
        filename: Original filename.
        title: Extracted or fallback title.
        page_count: Total PDF page count.
        word_count: Approximate word count.
        upload_time: UTC upload timestamp.
        status: Processing state.
        progress_percentage: Processing progress percentage.
        current_stage: Human readable stage message.
        input_type: 'pdf' or 'text'.
        file_size_bytes: File size in bytes.
        document_stats: Full coverage processing statistics.
    """

    paper_id: str
    filename: str
    title: str
    page_count: int
    word_count: int
    upload_time: datetime
    status: str = "Completed"
    progress_percentage: int = 100
    current_stage: str = "Completed"
    input_type: str = "pdf"
    file_size_bytes: int = 0
    document_stats: Optional[DocumentProcessingStats] = None


class TextAnalysisRequest(BaseModel):
    """Payload for POST /api/analyze-text endpoint."""

    title: str | None = None
    text: str


class RenamePaperRequest(BaseModel):
    """Payload for PATCH /api/papers/{paper_id} endpoint."""

    title: str


class ProcessingStatus(BaseModel):
    """Payload for GET /api/status/{paper_id} and GET /api/analysis/status/{paper_id} endpoints."""

    paper_id: str
    status: str = "PROCESSING"  # e.g., 'UPLOADING', 'QUEUED', 'PROCESSING', 'COMPLETED', 'FAILED'
    state: str = "Processing"    # e.g., 'Queued', 'Processing', 'Completed', 'Failed'
    stage: str = "Processing"
    current_stage: str = "Processing"
    progress: int = 10
    progress_percentage: int = 10
    elapsed_time_seconds: float = 0.0
    estimated_remaining_seconds: float | None = None
    error_message: str | None = None


class PaperHistoryItem(BaseModel):
    """History event record for a document."""

    event_type: str  # e.g., 'Uploaded', 'Extracted', 'Analyzed', 'Compared', 'Exported', 'Downloaded'
    description: str
    timestamp: datetime


class BulkDeleteRequest(BaseModel):
    """Payload for DELETE /api/papers endpoint."""

    paper_ids: list[str]


class BulkDeleteResponse(BaseModel):
    """Response payload for bulk delete operations."""

    deleted_ids: list[str]
    failed_ids: list[str]
    message: str
