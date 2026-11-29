"""Chat service — Phase 5 & Strict Paper-Grounded RAG Assistant.

Provides strictly paper-grounded query processing over stored paper analysis results and raw text.
Rule UI-03 & Chat Workspace Rules:
- Uses ONLY local NLP extraction structures and paper-grounded TF-IDF retrieval index.
- Strictly NO external cloud LLM APIs, NO hallucinations.
- If answer is not supported by paper, returns clear refusal response.
- Read-only: does not mutate paper objects or analysis cache.
"""

import logging
from typing import List, Optional

from app.models.analysis import AnalysisResult
from app.models.chat import ChatMessage, ChatResponse
from app.models.comparison import ComparisonResult
from app.nlp.rag_engine import rag_engine
from app.store import paper_store

logger = logging.getLogger(__name__)


class ChatService:
    """Orchestrates strict paper-grounded RAG query matching for paper research assistant."""

    def process_query(
        self,
        paper_id: str,
        query: str,
        analysis: AnalysisResult,
        history: Optional[List[ChatMessage]] = None,
        comparison: Optional[ComparisonResult] = None,
    ) -> ChatResponse:
        """Process user question using local paper-grounded RAG engine.

        Args:
            paper_id: UUID of paper context.
            query: User prompt text.
            analysis: Stored AnalysisResult object.
            history: Optional conversation history.
            comparison: Optional active ComparisonResult.

        Returns:
            ChatResponse with answer, intent, source citations, and evidence quotes.
        """
        # Retrieve page records if available
        pages_data = None
        if paper_id in paper_store:
            record = paper_store[paper_id]
            pages_data = getattr(record, "pages", None)

        return rag_engine.answer_query(
            paper_id=paper_id,
            query=query,
            analysis=analysis,
            pages_data=pages_data,
            comparison=comparison,
        )


chat_service = ChatService()
