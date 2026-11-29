"""Document Structure & Findings Models — Phase 6.

Defines Pydantic schemas for paper structural hierarchy, key findings, and
experimental results/metrics.

Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

from typing import List, Optional

from pydantic import BaseModel, Field


class SectionNode(BaseModel):
    """A node in the hierarchical paper document structure tree."""

    section_id: str = Field(..., description="Unique section identifier.")
    title: str = Field(..., description="Section title heading text.")
    section_category: str = Field(
        ..., description="Canonical category (e.g. Introduction, Methodology)."
    )
    level: int = Field(
        default=1,
        description="Heading depth level (1 for main section, 2 for subsection).",
    )
    page_number: int = Field(default=1, description="Estimated 1-indexed page number.")
    word_count: int = Field(default=0, description="Word count in section.")
    content_excerpt: str = Field(
        default="", description="First 400 chars of section text."
    )
    children: List["SectionNode"] = Field(
        default_factory=list, description="Child subsections."
    )


class FindingItem(BaseModel):
    """A single extracted research finding or key insight."""

    finding_id: str = Field(..., description="Unique finding ID.")
    sentence_text: str = Field(..., description="Verbatim source sentence text.")
    category: str = Field(
        default="Key Finding",
        description="Category (Problem, Objective, Solution, Finding).",
    )
    source_page: int = Field(default=1, description="1-indexed source page number.")
    source_section: str = Field(
        default="Results", description="Source section heading."
    )
    importance_score: float = Field(
        default=0.85, description="Importance score (0.0 to 1.0)."
    )


class ResultMetric(BaseModel):
    """A quantitative metric or experimental result extracted from text."""

    metric_name: str = Field(
        ..., description="Metric name (e.g. Accuracy, F1-Score, Processing Time)."
    )
    metric_value: str = Field(
        ..., description="Extracted quantitative value string (e.g. 96.4%, 12ms)."
    )
    sentence_text: str = Field(..., description="Original context sentence.")
    source_page: int = Field(default=1, description="1-indexed source page number.")
    source_section: str = Field(
        default="Results", description="Source section heading."
    )
