"""Export API endpoint — Phase 5.

GET /api/export/{paper_id}?format=pdf|csv|docx|json — Download full report file stream.
- Stage 1: Loading paper
- Stage 2: Loading analysis (auto-triggers nlp_service.analyze_paper if missing)
- Stage 3: Building report and embedding charts
- Stage 4: Streaming file response
- Stage 5: Finished
"""

import logging
import urllib.parse
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status
from fastapi.responses import StreamingResponse

from app.models.export import ExportFormat
from app.services.export_service import export_service
from app.services.nlp_service import nlp_service
from app.services.pdf_service import rehydrate_paper_from_disk
from app.store import analysis_store, comparison_store, paper_store

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Export"])


@router.get("/export/{paper_id}")
async def export_analysis_report(
    paper_id: str,
    format: ExportFormat = Query(
        ExportFormat.PDF, description="Export format (pdf, csv, docx, json)"
    ),
    include_comparison: Optional[bool] = Query(
        False, description="Whether to include active comparison data"
    ),
):
    """Download analysis report in PDF, CSV, DOCX, or JSON format.

    - Stage 1: Load paper & analysis from store or auto-generate from disk.
    - Stage 2: Build report and embed charts.
    - Stage 3: Stream file response.
    """
    logger.info(f"[EXPORT] Stage 1: Loading paper & analysis for '{paper_id}'")

    if paper_id in analysis_store:
        analysis = analysis_store[paper_id]
    else:
        paper = paper_store.get(paper_id)
        if not paper:
            paper = rehydrate_paper_from_disk(paper_id)

        if not paper:
            logger.error(f"[EXPORT] Paper '{paper_id}' not found in store or on disk.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Paper with ID '{paper_id}' not found.",
            )

        logger.info(f"[EXPORT] Analysis missing for '{paper_id}'. Auto-generating analysis...")
        try:
            analysis = nlp_service.analyze_paper(paper)
            analysis_store[paper_id] = analysis
            logger.info(f"[EXPORT] Auto-generated analysis successfully for '{paper_id}'")
        except Exception as exc:
            logger.error(f"[EXPORT] Auto-analysis generation failed for '{paper_id}': {exc}")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Analysis not generated for paper '{paper_id}': {str(exc)}",
            )

    comparison = None
    if include_comparison:
        for comp in comparison_store.values():
            if comp.paper_1_id == paper_id or comp.paper_2_id == paper_id:
                comparison = comp
                break

    safe_title = "".join(
        c if c.isalnum() or c in (" ", "_", "-") else "_" for c in analysis.title
    ).strip()
    safe_title = safe_title.replace(" ", "_")[:50] or "analysis_report"

    logger.info(f"[EXPORT] Stage 2: Building {format.value.upper()} report and embedding charts for '{paper_id}'")

    try:
        if format == ExportFormat.PDF:
            pdf_buffer = export_service.generate_pdf(analysis, comparison)
            logger.info(f"[EXPORT] Stage 3: Streaming PDF file response for '{paper_id}'")
            headers = {
                "Content-Disposition": f"attachment; filename*=UTF-8''{urllib.parse.quote(safe_title)}_report.pdf"
            }
            logger.info(f"[EXPORT] Stage 4: Finished export generation for '{paper_id}'")
            return StreamingResponse(
                pdf_buffer, media_type="application/pdf", headers=headers
            )

        elif format == ExportFormat.CSV:
            csv_stream = export_service.generate_csv(analysis, comparison)
            logger.info(f"[EXPORT] Stage 3: Streaming CSV file response for '{paper_id}'")
            headers = {
                "Content-Disposition": f"attachment; filename*=UTF-8''{urllib.parse.quote(safe_title)}_export.csv"
            }
            logger.info(f"[EXPORT] Stage 4: Finished export generation for '{paper_id}'")
            return StreamingResponse(csv_stream, media_type="text/csv", headers=headers)

        elif format == ExportFormat.DOCX:
            docx_buffer = export_service.generate_docx(analysis, comparison)
            logger.info(f"[EXPORT] Stage 3: Streaming DOCX file response for '{paper_id}'")
            headers = {
                "Content-Disposition": f"attachment; filename*=UTF-8''{urllib.parse.quote(safe_title)}_report.docx"
            }
            logger.info(f"[EXPORT] Stage 4: Finished export generation for '{paper_id}'")
            return StreamingResponse(
                docx_buffer,
                media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                headers=headers,
            )

        elif format == ExportFormat.JSON:
            json_buffer = export_service.generate_json(analysis, comparison)
            logger.info(f"[EXPORT] Stage 3: Streaming JSON file response for '{paper_id}'")
            headers = {
                "Content-Disposition": f"attachment; filename*=UTF-8''{urllib.parse.quote(safe_title)}_analysis.json"
            }
            logger.info(f"[EXPORT] Stage 4: Finished export generation for '{paper_id}'")
            return StreamingResponse(
                json_buffer, media_type="application/json", headers=headers
            )

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported export format '{format}'. Use pdf, csv, docx, or json.",
            )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"[EXPORT] Stage 2 Error: Export generation failed for '{paper_id}': {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export generation failed for paper '{paper_id}': {str(exc)}",
        )
