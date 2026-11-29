"""Pydantic models for Architecture Analysis — Phase 6 Enterprise Enhancement.

Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

from typing import List

from pydantic import BaseModel, Field


class ArchitectureSection(BaseModel):
    """A single detected architecture or methodology section.

    Attributes:
        title: Raw heading text as found in document.
        section: Canonical section category name.
        page_number: Estimated page number (1-indexed).
        paragraph: Extracted section content (up to 800 chars).
        confidence: Detection confidence score (0.0 to 1.0).
    """

    title: str = Field(..., description="Raw heading text from document")
    section: str = Field(..., description="Canonical section category")
    page_number: int = Field(default=1, description="Estimated 1-indexed page number")
    paragraph: str = Field(default="", description="Section content excerpt")
    confidence: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Detection confidence score 0.0 to 1.0",
    )


class ArchitectureAnalysis(BaseModel):
    """Complete architecture analysis result for a research paper.

    Attributes:
        sections: All detected architecture/methodology sections.
        has_architecture: Whether any architecture content was found.
        diagram_descriptions: Paragraphs describing figures or block diagrams.
        processing_time_ms: Time taken by the analyzer in milliseconds.
    """

    sections: List[ArchitectureSection] = Field(
        default_factory=list, description="Detected architecture sections"
    )
    has_architecture: bool = Field(
        default=False, description="Whether architecture content was detected"
    )
    diagram_descriptions: List[str] = Field(
        default_factory=list,
        description="Paragraphs that describe block diagrams or system flow figures",
    )
    processing_time_ms: int = Field(
        default=0, description="Analyzer processing time in milliseconds"
    )
