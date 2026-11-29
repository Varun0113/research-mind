from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from app.models.analysis import AnalysisResult
from app.models.paper import ProcessingStatus
from app.services.nlp_service import nlp_service
from app.store import analysis_store, comparison_store, history_store, paper_store, status_store

router = APIRouter(prefix="/api", tags=["analysis"])


@router.get(
    "/analysis/status/{paper_id}",
    response_model=ProcessingStatus,
    summary="Get analysis processing status for a paper",
)
async def get_analysis_status(paper_id: str) -> ProcessingStatus:
    """Retrieve real-time processing status for a paper.

    Args:
        paper_id: UUID of the uploaded paper.

    Returns:
        ProcessingStatus object indicating state, stage, and progress.
    """
    from app.api.upload import get_processing_status
    return await get_processing_status(paper_id)


@router.get(
    "/analysis/{paper_id}",
    response_model=AnalysisResult,
    status_code=status.HTTP_200_OK,
    summary="Get complete NLP analysis result for a paper",
)
async def get_analysis(paper_id: str):
    """Retrieve full NLP analysis for a given paper_id.

    If analysis is cached, returns cached result.
    If paper exists but analysis is missing, automatically generates, caches, and returns analysis.
    Only returns 404 if the paper does not exist in store or on disk.

    Args:
        paper_id: UUID of the uploaded paper.

    Returns:
        AnalysisResult containing summary, keywords, NER, POS, topics, statistics, sections.

    Raises:
        HTTPException 404: If paper_id does not exist in paper_store or on disk.
        HTTPException 422: If background processing failed.
    """
    # 1. Check cache first
    if paper_id in analysis_store:
        return analysis_store[paper_id]

    # 2. Check uploaded paper store, attempt disk re-hydration if missing from memory
    paper_record = paper_store.get(paper_id)
    if not paper_record:
        from app.services.pdf_service import rehydrate_paper_from_disk
        paper_record = rehydrate_paper_from_disk(paper_id)

    # 3. Genuine 404: Paper not found in memory OR on disk
    if not paper_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paper with ID '{paper_id}' not found.",
        )

    st = status_store.get(paper_id, {})
    current_state = st.get("state", paper_record.status or "Completed")

    # If paper is currently processing, return 202 Accepted instead of 404!
    if current_state.upper() in ["PROCESSING", "QUEUED", "UPLOADING"] or current_state in ["Processing", "Queued", "Uploading"]:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content={
                "paper_id": paper_id,
                "status": current_state.upper(),
                "state": current_state,
                "progress": st.get("progress_percentage", paper_record.progress_percentage or 10),
                "progress_percentage": st.get("progress_percentage", paper_record.progress_percentage or 10),
                "stage": st.get("current_stage", paper_record.current_stage or "Processing"),
                "current_stage": st.get("current_stage", paper_record.current_stage or "Processing"),
                "detail": f"Analysis for paper '{paper_id}' is currently processing. Poll /api/analysis/status/{paper_id}.",
            },
        )

    # If processing failed, raise 422
    if current_state.upper() in ["FAILED"] or current_state == "Failed":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=st.get("error_message") or f"Analysis failed for paper '{paper_id}'.",
        )

    # 4. Auto-generate, store & return analysis
    result = nlp_service.analyze_paper(paper_record)
    analysis_store[paper_id] = result
    return result


@router.post(
    "/analysis/{paper_id}/reanalyze",
    response_model=AnalysisResult,
    summary="Re-analyze an uploaded paper, bypassing and updating the cache",
)
@router.post(
    "/reanalyze/{paper_id}",
    response_model=AnalysisResult,
    summary="Re-analyze an uploaded paper, bypassing and updating the cache (alias)",
)
async def reanalyze_paper(paper_id: str) -> AnalysisResult:
    """Regenerate NLP analysis for a paper even if cached, updating analysis_store."""
    paper_record = paper_store.get(paper_id)
    if not paper_record:
        from app.services.pdf_service import rehydrate_paper_from_disk
        paper_record = rehydrate_paper_from_disk(paper_id)

    if not paper_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paper with ID '{paper_id}' not found.",
        )

    # Invalidate existing analysis & comparison cache
    if paper_id in analysis_store:
        del analysis_store[paper_id]

    keys_to_del = [k for k in comparison_store.keys() if paper_id in k]
    for k in keys_to_del:
        del comparison_store[k]

    # Re-run NLP pipeline
    result = nlp_service.analyze_paper(paper_record)
    analysis_store[paper_id] = result

    # Log history event
    if paper_id not in history_store:
        history_store[paper_id] = []
    history_store[paper_id].append(
        {
            "event_type": "Analyzed",
            "description": f"Regenerated full NLP analysis for paper '{paper_record.title}'",
            "timestamp": datetime.utcnow(),
        }
    )

    return result


