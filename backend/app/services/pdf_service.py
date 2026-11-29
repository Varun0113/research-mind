"""PDF processing service — Phase 2 & Full-Paper Page-Aware Ingestion.

Module responsibility: Orchestrate PDF extraction, text cleaning, page-level tracking,
and document processing coverage metrics.
Controllers call this service; this service calls nlp/extractor.py and
nlp/cleaner.py. It never calls api/ modules (Rule C-02).
"""

from datetime import datetime
import logging
from pathlib import Path
from typing import Optional

import fitz  # PyMuPDF — used only for exception type
from app.config import settings
from app.models.paper import DocumentProcessingStats
from app.nlp.cleaner import TextCleaner
from app.nlp.extractor import PDFExtractor
from app.store import PaperRecord, paper_store
from app.utils.file_utils import save_upload

logger = logging.getLogger(__name__)

_extractor = PDFExtractor()
_cleaner = TextCleaner()


def process_upload(
    paper_id: str,
    filename: str,
    file_bytes: bytes,
) -> PaperRecord:
    """Validate, save, extract, clean, and store an uploaded PDF with full page coverage.

    Args:
        paper_id: Pre-generated UUID for this paper.
        filename: Original filename from the upload.
        file_bytes: Raw bytes of the uploaded PDF.

    Returns:
        A PaperRecord containing raw_text, clean_text, per-page records, and coverage metrics.
    """
    # 1. Save to disk — path uses paper_id only (Rule PDF-02)
    pdf_path: Path = save_upload(paper_id, file_bytes, settings.upload_dir)

    try:
        # 2. Extract full document
        extracted: dict = _extractor.extract(pdf_path)
        pages_data = extracted.get("pages_data", [])

        # 3. Clean pages with document-level repetition filter
        cleaned_pages = _cleaner.clean_pages(pages_data)
        clean_text = "\n\n".join(
            p.get("clean_text", "") for p in cleaned_pages if p.get("clean_text")
        ).strip()

        if not clean_text:
            clean_text = _cleaner.clean(extracted["raw_text"])

        # 4. Validate non-empty
        if not clean_text.strip():
            raise ValueError("PDF contains no extractable text after cleaning.")

        metadata: dict = extracted["metadata"]
        raw_text: str = extracted["raw_text"]
        word_count: int = len(clean_text.split())
        stats_dict = extracted.get("processing_stats", {})

        doc_stats = DocumentProcessingStats(
            total_pages=stats_dict.get("total_pages", metadata["page_count"]),
            processed_pages=stats_dict.get("processed_pages", len(cleaned_pages)),
            successful_text_pages=stats_dict.get("successful_text_pages", len(cleaned_pages)),
            empty_text_pages=stats_dict.get("empty_text_pages", 0),
            image_heavy_pages=stats_dict.get("image_heavy_pages", 0),
            failed_pages=stats_dict.get("failed_pages", 0),
            total_characters=len(clean_text),
            total_words=word_count,
            total_sentences=0,
        )

        # 5. Build record
        record = PaperRecord(
            paper_id=paper_id,
            filename=filename,
            title=metadata["title"],
            raw_text=raw_text,
            clean_text=clean_text,
            page_count=metadata["page_count"],
            word_count=word_count,
            character_count=len(clean_text),
            upload_timestamp=datetime.utcnow(),
            status="Completed",
            progress_percentage=100,
            current_stage="Completed",
            input_type="pdf",
            file_size_bytes=len(file_bytes),
            pages=cleaned_pages,
            document_stats=doc_stats,
        )

        # 6. Persist in-memory store
        paper_store[paper_id] = record
        logger.info(
            "Stored paper '%s' (id=%s, pages=%d, words=%d)",
            record.title,
            paper_id,
            record.page_count,
            record.word_count,
        )
        return record

    except (fitz.FileDataError, ValueError):
        # Clean up the saved file if extraction fails
        if pdf_path.exists():
            pdf_path.unlink()
            logger.warning(
                "Removed orphaned upload after extraction failure: %s", pdf_path
            )
        raise


def process_text_input(
    paper_id: str,
    title: str | None,
    text: str,
) -> PaperRecord:
    """Validate, clean, and store a pasted text input.

    Args:
        paper_id: Unique UUID for the document.
        title: Optional document title.
        text: Raw pasted text string.

    Returns:
        PaperRecord populated with clean text and metadata.
    """
    if not text or not text.strip():
        raise ValueError("Submitted text cannot be empty.")

    clean_text = _cleaner.clean(text)
    doc_title = title.strip() if title and title.strip() else f"Pasted Text Document ({datetime.utcnow().strftime('%Y-%m-%d %H:%M')})"
    word_count = len(clean_text.split())
    page_count = max(1, word_count // 400)

    doc_stats = DocumentProcessingStats(
        total_pages=page_count,
        processed_pages=page_count,
        successful_text_pages=page_count,
        empty_text_pages=0,
        image_heavy_pages=0,
        failed_pages=0,
        total_characters=len(clean_text),
        total_words=word_count,
        total_sentences=0,
    )

    pages_data = [
        {
            "page_number": 1,
            "raw_text": text,
            "clean_text": clean_text,
            "char_count": len(clean_text),
            "word_count": word_count,
            "image_count": 0,
            "drawing_count": 0,
        }
    ]

    record = PaperRecord(
        paper_id=paper_id,
        filename=f"{doc_title[:30]}.txt",
        title=doc_title,
        raw_text=text,
        clean_text=clean_text,
        page_count=page_count,
        word_count=word_count,
        character_count=len(clean_text),
        upload_timestamp=datetime.utcnow(),
        status="Completed",
        progress_percentage=100,
        current_stage="Completed",
        input_type="text",
        file_size_bytes=len(text.encode("utf-8")),
        pages=pages_data,
        document_stats=doc_stats,
    )

    paper_store[paper_id] = record
    logger.info("Stored pasted text record id=%s title='%s'", paper_id, doc_title)
    return record


def rehydrate_paper_from_disk(paper_id: str) -> Optional[PaperRecord]:
    """If paper_store lost a record (e.g. after server restart), attempt to re-hydrate from uploads/{paper_id}.pdf on disk."""
    if paper_id in paper_store:
        return paper_store[paper_id]

    pdf_path = settings.upload_dir / f"{paper_id}.pdf"
    if not pdf_path.exists():
        return None

    try:
        extracted = _extractor.extract(pdf_path)
        pages_data = extracted.get("pages_data", [])
        cleaned_pages = _cleaner.clean_pages(pages_data)
        clean_text = "\n\n".join(
            p.get("clean_text", "") for p in cleaned_pages if p.get("clean_text")
        ).strip()

        if not clean_text:
            clean_text = _cleaner.clean(extracted["raw_text"])

        metadata = extracted["metadata"]
        raw_text = extracted["raw_text"]
        word_count = len(clean_text.split())
        stats_dict = extracted.get("processing_stats", {})

        doc_stats = DocumentProcessingStats(
            total_pages=stats_dict.get("total_pages", metadata["page_count"]),
            processed_pages=stats_dict.get("processed_pages", len(cleaned_pages)),
            successful_text_pages=stats_dict.get("successful_text_pages", len(cleaned_pages)),
            empty_text_pages=stats_dict.get("empty_text_pages", 0),
            image_heavy_pages=stats_dict.get("image_heavy_pages", 0),
            failed_pages=stats_dict.get("failed_pages", 0),
            total_characters=len(clean_text),
            total_words=word_count,
            total_sentences=0,
        )

        record = PaperRecord(
            paper_id=paper_id,
            filename=f"paper_{paper_id[:8]}.pdf",
            title=metadata.get("title") or f"Document {paper_id[:8]}",
            raw_text=raw_text,
            clean_text=clean_text,
            page_count=metadata.get("page_count", 1),
            word_count=word_count,
            character_count=len(clean_text),
            upload_timestamp=datetime.utcnow(),
            status="Completed",
            progress_percentage=100,
            current_stage="Completed",
            input_type="pdf",
            file_size_bytes=pdf_path.stat().st_size if pdf_path.exists() else 0,
            pages=cleaned_pages,
            document_stats=doc_stats,
        )
        paper_store[paper_id] = record
        logger.info("Re-hydrated paper_id=%s from disk PDF.", paper_id)
        return record
    except Exception as exc:
        logger.warning("Failed to re-hydrate paper_id=%s from disk: %s", paper_id, exc)
        return None


def rehydrate_all_papers_from_disk() -> list[PaperRecord]:
    """Scan upload_dir for any PDF files not yet in paper_store and re-hydrate them into memory."""
    if not settings.upload_dir.exists():
        return list(paper_store.values())

    for pdf_path in settings.upload_dir.glob("*.pdf"):
        paper_id = pdf_path.stem
        if paper_id not in paper_store:
            rehydrate_paper_from_disk(paper_id)

    return list(paper_store.values())
