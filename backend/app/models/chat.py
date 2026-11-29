"""Pydantic schemas for Chat Workspace — Phase 5 & Paper-Grounded RAG.

Defines message structures, request models, and response models
for the paper-contextual research assistant.
Rule API-02: Pydantic models for all inputs and outputs.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """Single chat message in conversation history."""

    role: str = Field(..., description="Role of speaker: 'user' or 'assistant'")
    content: str = Field(..., description="Message text content")
    intent: Optional[str] = Field(
        None, description="Identified NLP intent if assistant message"
    )
    source_pages: List[int] = Field(
        default_factory=list, description="Source PDF page numbers"
    )
    source_sections: List[str] = Field(
        default_factory=list, description="Source section names"
    )
    evidence_snippets: List[str] = Field(
        default_factory=list, description="Exact quotes from paper used for answer"
    )


class ChatRequest(BaseModel):
    """Request payload for POST /api/chat."""

    paper_id: str = Field(..., description="UUID of the active paper context")
    query: str = Field(..., description="User query or question text")
    history: List[ChatMessage] = Field(
        default_factory=list, description="Previous conversation history"
    )


class ChatResponse(BaseModel):
    """Response payload for POST /api/chat — Strict Paper-Grounded RAG."""

    paper_id: str = Field(..., description="UUID of the paper context")
    query: str = Field(..., description="Original user query")
    answer: str = Field(..., description="Contextual answer strictly from paper evidence")
    intent: str = Field(..., description="Matched intent or 'rag_answer' / 'refusal'")
    relevant_context: List[str] = Field(
        default_factory=list, description="Snippets or context used for answer"
    )
    source_pages: List[int] = Field(
        default_factory=list, description="Source PDF page numbers"
    )
    source_sections: List[str] = Field(
        default_factory=list, description="Source document sections"
    )
    evidence_snippets: List[str] = Field(
        default_factory=list, description="Verbatim text evidence from paper"
    )
    is_grounded: bool = Field(
        default=True, description="True if answer is directly supported by paper"
    )
