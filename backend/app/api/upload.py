import asyncio
import logging
from pathlib import Path
import time
import uuid
from datetime import datetime

import fitz  # PyMuPDF — imported for exception type only
from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response

from app.config import settings
from app.models.paper import (
    BulkDeleteRequest,
    BulkDeleteResponse,
    PaperHistoryItem,
    PaperMeta,
    PaperSummary,
    ProcessingStatus,
    RenamePaperRequest,
    TextAnalysisRequest,
)

from app.services.nlp_service import nlp_service
from app.services.pdf_service import process_text_input, process_upload
from app.store import (
    analysis_store,
    comparison_store,
    history_store,
    paper_store,
    status_store,
)
from app.utils.file_utils import delete_upload

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["upload"])

# Allowed MIME types and extension for PDF validation (Rule PDF-03)
_ALLOWED_CONTENT_TYPES = {"application/pdf"}
_PDF_MAGIC_BYTES = b"%PDF"


def _run_background_analysis(paper_id: str):
    """Execute NLP analysis pipeline in background thread."""
    if paper_id not in paper_store:
        return
    record = paper_store[paper_id]
    try:
        nlp_service.analyze_paper(record)
    except Exception as exc:
        logger.exception("Background analysis failed for paper_id=%s: %s", paper_id, exc)
        if paper_id in status_store:
            status_store[paper_id].update(
                {
                    "state": "Failed",
                    "current_stage": "Analysis Failed",
                    "progress_percentage": 0,
                    "error_message": "Unable to analyze document. It may be corrupted or contain unsupported formatting.",
                }
            )
        record.status = "Failed"
        record.current_stage = "Failed"


@router.post(
    "/upload",
    response_model=PaperMeta,
    status_code=200,
    summary="Upload a PDF for processing",
    response_description="Paper metadata returned immediately while processing continues asynchronously.",
)
async def upload_pdf(file: UploadFile, background_tasks: BackgroundTasks) -> PaperMeta:
    """Accept a PDF upload, validate it, save it, initialize status, and trigger async NLP background processing."""
    filename: str = file.filename or "unknown.pdf"

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file extension. Only .pdf files are accepted. Received: '{filename}'.",
        )

    content_type: str = file.content_type or ""
    if content_type.lower() not in _ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid MIME type '{content_type}'. Only 'application/pdf' is accepted.",
        )

    file_bytes: bytes = await file.read()
    size_bytes: int = len(file_bytes)
    if size_bytes == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes).")

    if size_bytes > settings.max_upload_size_bytes:
        limit_mb: int = settings.max_upload_size_mb
        raise HTTPException(
            status_code=413,
            detail=f"File too large: {size_bytes / 1_048_576:.1f} MB. Maximum allowed size is {limit_mb} MB.",
        )

    if not file_bytes.startswith(_PDF_MAGIC_BYTES):
        raise HTTPException(
            status_code=415,
            detail="File does not appear to be a valid PDF. Signature (%PDF) missing.",
        )

    paper_id: str = str(uuid.uuid4())

    try:
        record = process_upload(paper_id, filename, file_bytes)
        record.status = "Processing"
        record.progress_percentage = 10
        record.current_stage = "Extracting PDF"
        record.file_size_bytes = size_bytes

        # Initialize status store
        status_store[paper_id] = {
            "paper_id": paper_id,
            "state": "Processing",
            "current_stage": "Extracting PDF",
            "progress_percentage": 10,
            "elapsed_time_seconds": 0.0,
            "estimated_remaining_seconds": 15.0,
            "error_message": None,
            "start_time": time.time(),
        }

        # Initialize history store
        history_store[paper_id] = [
            {
                "event_type": "Uploaded",
                "description": f"Uploaded PDF '{filename}' ({size_bytes / 1024:.1f} KB, {record.page_count} pages)",
                "timestamp": datetime.utcnow(),
            },
            {
                "event_type": "Extracted",
                "description": f"Extracted {record.word_count} words across {record.page_count} pages",
                "timestamp": datetime.utcnow(),
            },
        ]

        # Trigger background analysis so API returns immediately without timeout!
        background_tasks.add_task(_run_background_analysis, paper_id)

    except fitz.FileDataError as exc:
        logger.error("PyMuPDF FileDataError for paper_id=%s: %s", paper_id, exc)
        raise HTTPException(
            status_code=422,
            detail="The PDF could not be opened. It may be corrupt or password-protected.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("Unexpected error during upload (paper_id=%s)", paper_id)
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during PDF processing.",
        ) from exc

    return PaperMeta(
        paper_id=record.paper_id,
        filename=record.filename,
        title=record.title,
        page_count=record.page_count,
        word_count=record.word_count,
        character_count=record.character_count,
        upload_time=record.upload_timestamp,
        status="Processing",
        progress_percentage=10,
        current_stage="Extracting PDF",
        input_type="pdf",
        file_size_bytes=size_bytes,
    )


@router.post(
    "/analyze-text",
    response_model=PaperMeta,
    status_code=200,
    summary="Analyze pasted text input",
)
async def analyze_text(request: TextAnalysisRequest, background_tasks: BackgroundTasks) -> PaperMeta:
    """Accept pasted text, validate it, store it, and run async NLP background processing."""
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="Submitted text cannot be empty.")

    paper_id: str = str(uuid.uuid4())
    try:
        record = process_text_input(paper_id, request.title, request.text)
        record.status = "Processing"
        record.progress_percentage = 10
        record.current_stage = "Cleaning Text"

        status_store[paper_id] = {
            "paper_id": paper_id,
            "state": "Processing",
            "current_stage": "Cleaning Text",
            "progress_percentage": 10,
            "elapsed_time_seconds": 0.0,
            "estimated_remaining_seconds": 5.0,
            "error_message": None,
            "start_time": time.time(),
        }

        history_store[paper_id] = [
            {
                "event_type": "Pasted",
                "description": f"Submitted pasted text document '{record.title}' ({record.word_count} words)",
                "timestamp": datetime.utcnow(),
            }
        ]

        background_tasks.add_task(_run_background_analysis, paper_id)

    except Exception as exc:
        logger.exception("Text submission error for paper_id=%s: %s", paper_id, exc)
        raise HTTPException(status_code=422, detail=f"Failed to process text input: {str(exc)}") from exc

    return PaperMeta(
        paper_id=record.paper_id,
        filename=record.filename,
        title=record.title,
        page_count=record.page_count,
        word_count=record.word_count,
        character_count=record.character_count,
        upload_time=record.upload_timestamp,
        status="Processing",
        progress_percentage=10,
        current_stage="Cleaning Text",
        input_type="text",
        file_size_bytes=record.file_size_bytes,
    )


@router.get(
    "/status/{paper_id}",
    response_model=ProcessingStatus,
    summary="Get real-time background processing status",
)
async def get_processing_status(paper_id: str) -> ProcessingStatus:
    """Retrieve real-time processing stage, progress percentage, and time estimate for a paper."""
    if paper_id not in paper_store:
        raise HTTPException(status_code=404, detail=f"Paper '{paper_id}' not found.")

    record = paper_store[paper_id]
    st = status_store.get(
        paper_id,
        {
            "paper_id": paper_id,
            "state": record.status,
            "current_stage": record.current_stage,
            "progress_percentage": record.progress_percentage,
            "elapsed_time_seconds": 0.0,
            "estimated_remaining_seconds": 0.0,
            "error_message": None,
        },
    )

    elapsed = round(time.time() - st.get("start_time", time.time()), 1)
    progress_val = st.get("progress_percentage", record.progress_percentage or 100)
    stage_val = st.get("current_stage", record.current_stage or "Completed")
    state_val = st.get("state", record.status or "Completed")
    status_code_str = state_val.upper()

    est_rem = (
        round((elapsed / max(1, progress_val)) * (100 - progress_val), 1)
        if progress_val > 5 and progress_val < 100
        else 0.0
    )

    return ProcessingStatus(
        paper_id=paper_id,
        status=status_code_str,
        state=state_val,
        stage=stage_val,
        current_stage=stage_val,
        progress=progress_val,
        progress_percentage=progress_val,
        elapsed_time_seconds=elapsed,
        estimated_remaining_seconds=est_rem if progress_val < 100 else 0.0,
        error_message=st.get("error_message"),
    )



@router.get(
    "/papers",
    response_model=list[PaperSummary],
    summary="List all uploaded papers",
)
async def list_papers() -> list[PaperSummary]:
    """Return metadata for all papers currently in the in-memory store."""
    return [
        PaperSummary(
            paper_id=record.paper_id,
            filename=record.filename,
            title=record.title,
            page_count=record.page_count,
            word_count=record.word_count,
            upload_time=record.upload_timestamp,
            status=record.status,
            progress_percentage=record.progress_percentage,
            current_stage=record.current_stage,
            input_type=record.input_type,
            file_size_bytes=record.file_size_bytes,
        )
        for record in paper_store.values()
    ]




@router.patch(
    "/papers/{paper_id}",
    response_model=PaperMeta,
    summary="Rename an uploaded paper title",
)
async def rename_paper(paper_id: str, request: RenamePaperRequest) -> PaperMeta:
    """Update paper title in paper_store and analysis_store."""
    if paper_id not in paper_store:
        raise HTTPException(status_code=404, detail=f"Paper '{paper_id}' not found.")

    record = paper_store[paper_id]
    new_title = request.title.strip()
    if not new_title:
        raise HTTPException(status_code=400, detail="Title cannot be empty.")

    record.title = new_title

    if paper_id in analysis_store:
        analysis_store[paper_id].title = new_title
        if hasattr(analysis_store[paper_id], "metadata"):
            analysis_store[paper_id].metadata.title = new_title

    if paper_id not in history_store:
        history_store[paper_id] = []
    history_store[paper_id].append(
        {
            "event_type": "Renamed",
            "description": f"Renamed paper to '{new_title}'",
            "timestamp": datetime.utcnow(),
        }
    )

    return PaperMeta(
        paper_id=record.paper_id,
        filename=record.filename,
        title=record.title,
        page_count=record.page_count,
        word_count=record.word_count,
        character_count=record.character_count,
        upload_time=record.upload_timestamp,
        status=record.status,
        progress_percentage=record.progress_percentage,
        current_stage=record.current_stage,
        input_type=record.input_type,
        file_size_bytes=record.file_size_bytes,
    )


@router.get(
    "/papers/{paper_id}/download",
    summary="Download original uploaded PDF or raw text file",
)
async def download_original_pdf(paper_id: str):
    """Stream the original uploaded PDF or text file for a paper."""
    if paper_id not in paper_store:
        raise HTTPException(status_code=404, detail=f"Paper '{paper_id}' not found.")

    record = paper_store[paper_id]

    if paper_id not in history_store:
        history_store[paper_id] = []
    history_store[paper_id].append(
        {
            "event_type": "Downloaded",
            "description": f"Downloaded original document file '{record.filename}'",
            "timestamp": datetime.utcnow(),
        }
    )

    if record.input_type == "text":
        filename = f"{record.title[:30]}.txt".replace(" ", "_")
        return Response(
            content=record.raw_text.encode("utf-8"),
            media_type="text/plain",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    pdf_path = settings.upload_dir / f"{paper_id}.pdf"
    if not pdf_path.exists():
        raise HTTPException(status_code=404, detail="Original PDF file not found on disk.")

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=record.filename,
    )


@router.get(
    "/papers/{paper_id}/history",
    response_model=list[PaperHistoryItem],
    summary="Get paper process history log",
)
async def get_paper_history(paper_id: str) -> list[PaperHistoryItem]:
    """Retrieve full history event log for a paper."""
    if paper_id not in paper_store:
        raise HTTPException(status_code=404, detail=f"Paper '{paper_id}' not found.")

    items = history_store.get(paper_id, [])
    return [
        PaperHistoryItem(
            event_type=item["event_type"],
            description=item["description"],
            timestamp=item["timestamp"],
        )
        for item in items
    ]


def perform_cascade_delete(paper_id: str) -> bool:
    """Cascade remove paper from paper_store, analysis_store, comparison_store, status_store, history_store, and disk."""
    deleted_any = False
    if paper_id in paper_store:
        del paper_store[paper_id]
        deleted_any = True

    if paper_id in analysis_store:
        del analysis_store[paper_id]
    if paper_id in status_store:
        del status_store[paper_id]
    if paper_id in history_store:
        del history_store[paper_id]

    keys_to_del = [k for k in comparison_store.keys() if paper_id in k]
    for k in keys_to_del:
        del comparison_store[k]

    try:
        delete_upload(paper_id, settings.upload_dir)
        deleted_any = True
    except Exception:
        pass

    return deleted_any


@router.delete(
    "/papers",
    response_model=BulkDeleteResponse,
    summary="Bulk delete papers by paper_ids",
)
async def bulk_delete_papers(request: BulkDeleteRequest) -> BulkDeleteResponse:
    """Delete multiple papers by paper_ids in one HTTP request."""
    deleted_ids: list[str] = []
    failed_ids: list[str] = []

    for paper_id in request.paper_ids:
        try:
            success = perform_cascade_delete(paper_id)
            if success or paper_id not in paper_store:
                deleted_ids.append(paper_id)
            else:
                failed_ids.append(paper_id)
        except Exception:
            failed_ids.append(paper_id)

    logger.info("Bulk deleted %d papers, failed %d", len(deleted_ids), len(failed_ids))
    return BulkDeleteResponse(
        deleted_ids=deleted_ids,
        failed_ids=failed_ids,
        message=f"Successfully deleted {len(deleted_ids)} paper(s).",
    )


@router.delete(
    "/papers/all",
    response_model=BulkDeleteResponse,
    summary="Delete all uploaded papers and clear all caches",
)
async def delete_all_papers() -> BulkDeleteResponse:
    """Cascade remove all papers from paper_store, analysis_store, comparison_store, status_store, history_store, and disk."""
    all_ids = list(paper_store.keys())
    if settings.upload_dir.exists():
        for pdf_path in settings.upload_dir.glob("*.pdf"):
            stem = pdf_path.stem
            if stem not in all_ids:
                all_ids.append(stem)

    deleted_ids: list[str] = []
    failed_ids: list[str] = []

    for paper_id in all_ids:
        try:
            perform_cascade_delete(paper_id)
            deleted_ids.append(paper_id)
        except Exception:
            failed_ids.append(paper_id)

    paper_store.clear()
    analysis_store.clear()
    comparison_store.clear()
    status_store.clear()
    history_store.clear()

    logger.info("Deleted all %d papers from system", len(deleted_ids))
    return BulkDeleteResponse(
        deleted_ids=deleted_ids,
        failed_ids=failed_ids,
        message=f"Successfully deleted all {len(deleted_ids)} paper(s).",
    )


@router.delete(
    "/papers/{paper_id}",
    summary="Delete a paper from the store, analysis cache, status store, and disk",
)
async def delete_paper(paper_id: str) -> JSONResponse:
    """Cascade remove single paper from paper_store, analysis_store, comparison_store, status_store, and disk."""
    if paper_id not in paper_store:
        raise HTTPException(status_code=404, detail=f"Paper '{paper_id}' not found.")

    perform_cascade_delete(paper_id)
    logger.info("Cascade deleted paper: %s", paper_id)
    return JSONResponse(content={"message": "deleted", "paper_id": paper_id})


@router.get(
    "/diagrams/{filename}",
    summary="Serve extracted diagram PNG artifact",
)
async def get_diagram_image(filename: str) -> Response:
    """Serve extracted architecture diagram PNG image file."""
    safe_filename = Path(filename).name
    diagram_path = settings.upload_dir / "diagrams" / safe_filename
    if not diagram_path.exists() or not diagram_path.is_file():
        raise HTTPException(status_code=404, detail="Diagram image not found.")
    return Response(content=diagram_path.read_bytes(), media_type="image/png")



