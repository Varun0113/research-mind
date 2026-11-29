"""Comparison API Router — Phase 4: Comparison API.

FastAPI endpoints for paper comparison operations:
- POST /api/compare

Rule API-01: Prefix routes with /api/.
Rule API-02: Use Pydantic models for request and response bodies.
"""

from fastapi import APIRouter, HTTPException, status

from app.models.comparison import ComparisonRequest, ComparisonResult
from app.services.comparison_service import comparison_service

router = APIRouter(prefix="/api", tags=["comparison"])


@router.post(
    "/compare",
    response_model=ComparisonResult,
    status_code=status.HTTP_200_OK,
    summary="Compare two research papers",
    description=(
        "Executes a multi-dimensional NLP comparison between two papers "
        "including keyword overlap, TF-IDF cosine & semantic "
        "similarity, NER entity overlap, LDA topic alignment, POS "
        "distribution, and text statistics."
    ),
)
async def compare_papers(request: ComparisonRequest) -> ComparisonResult:
    """Compare two papers identified by paper_id_1 and paper_id_2.

    Args:
        request: ComparisonRequest Pydantic model.

    Returns:
        ComparisonResult object containing similarity scores and metrics.

    Raises:
        HTTPException 400: If paper_id_1 == paper_id_2.
        HTTPException 404: If paper ID missing from analysis_store.
    """
    if request.paper_id_1 == request.paper_id_2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot compare a paper with itself.",
        )

    try:
        result = comparison_service.compare_papers(
            paper_id_1=request.paper_id_1,
            paper_id_2=request.paper_id_2,
        )
        from app.store import comparison_store

        comp_key = f"{request.paper_id_1}_{request.paper_id_2}"
        comparison_store[comp_key] = result
        return result
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err),
        )
    except KeyError as key_err:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(key_err),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Comparison failed: {str(exc)}",
        )
