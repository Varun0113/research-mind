"""Pydantic models for Conclusion Analysis — Phase 6 Enterprise Enhancement.

Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

from typing import List

from pydantic import BaseModel, Field


class ConclusionSection(BaseModel):
    """A single detected conclusion-related section.

    Attributes:
        section_key: Canonical section category (e.g. 'Conclusion', 'Future Work').
        content: Raw section text content.
        word_count: Number of words in the section.
    """

    section_key: str = Field(..., description="Canonical section category key")
    content: str = Field(default="", description="Raw section text")
    word_count: int = Field(default=0, description="Word count of section content")


class ConclusionAnalysis(BaseModel):
    """Complete conclusion and takeaway analysis for a research paper.

    Attributes:
        conclusion: Extracted conclusion section text.
        future_scope: Extracted future work / future scope text.
        limitations: Extracted limitations section text.
        research_contribution: Brief contribution statement from the paper.
        main_takeaways: Up to 10 key takeaway sentences from conclusion.
        top_key_points: Up to 10 important points from the full paper.
        keywords_from_conclusion: Top keywords extracted from conclusion text.
        has_conclusion: Whether any conclusion content was detected.
        detected_sections: All conclusion-related sections found.
        processing_time_ms: Analyzer processing time in milliseconds.
    """

    conclusion: str = Field(default="", description="Conclusion section text")
    future_scope: str = Field(default="", description="Future work section text")
    limitations: str = Field(default="", description="Limitations section text")
    research_contribution: str = Field(
        default="", description="Research contribution summary"
    )
    main_takeaways: List[str] = Field(
        default_factory=list, description="Up to 10 key takeaway sentences"
    )
    top_key_points: List[str] = Field(
        default_factory=list, description="Up to 10 important points from full paper"
    )
    keywords_from_conclusion: List[str] = Field(
        default_factory=list, description="Top keywords from conclusion text"
    )
    has_conclusion: bool = Field(
        default=False, description="Whether conclusion content was detected"
    )
    detected_sections: List[ConclusionSection] = Field(
        default_factory=list, description="All detected conclusion-related sections"
    )
    processing_time_ms: int = Field(
        default=0, description="Analyzer processing time in milliseconds"
    )
