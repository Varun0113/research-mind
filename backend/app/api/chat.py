"""Chat API endpoint — Phase 5.

POST /api/chat — Contextual question answering using local NLP.
Rule API-01: Prefix with /api/.
Rule API-02: Pydantic request and response models.
Rule UI-03: Chat isolation & read-only nature.
"""

from fastapi import APIRouter, HTTPException, status

from app.models.chat import ChatRequest, ChatResponse
from app.services.chat_service import chat_service
from app.store import analysis_store, comparison_store

router = APIRouter(prefix="/api", tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat_with_paper(request: ChatRequest) -> ChatResponse:
    """Chat with paper research assistant scoped to paper context.

    - Validates paper_id against in-memory analysis store.
    - Uses local NLP query matching (keywords, entities, summary, topics, stats).
    - Read-only; does not mutate paper analysis state.
    """
    if request.paper_id not in analysis_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paper with ID '{request.paper_id}' not found in analysis store.",
        )

    analysis = analysis_store[request.paper_id]

    # Check if there is an active comparison involving this paper
    comparison = None
    for comp in comparison_store.values():
        if comp.paper_1_id == request.paper_id or comp.paper_2_id == request.paper_id:
            comparison = comp
            break

    response = chat_service.process_query(
        paper_id=request.paper_id,
        query=request.query,
        analysis=analysis,
        history=request.history,
        comparison=comparison,
    )

    return response
