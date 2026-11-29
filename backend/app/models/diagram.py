"""Diagram Data Models — Phase 6 Visual Diagram Extraction.

Defines Pydantic schemas for extracted PDF architecture diagrams, workflows,
pipelines, and block figures.

Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class DiagramType(str, Enum):
    """Categorization of extracted visual diagrams."""

    SYSTEM_ARCHITECTURE = "System Architecture"
    SOFTWARE_ARCHITECTURE = "Software Architecture"
    WORKFLOW = "Workflow"
    DATA_FLOW = "Data Flow Diagram"
    PIPELINE = "Pipeline"
    FRAMEWORK = "Framework"
    MODEL_ARCHITECTURE = "Model Architecture"
    PROCESS_DIAGRAM = "Process Diagram"
    BLOCK_DIAGRAM = "Block Diagram"
    EXPERIMENTAL_SETUP = "Experimental Setup"
    METHODOLOGY_DIAGRAM = "Methodology Diagram"
    GENERAL_DIAGRAM = "General Diagram"


class ExtractedDiagram(BaseModel):
    """A single extracted visual figure/diagram artifact from a PDF page."""

    diagram_id: str = Field(..., description="Unique ID for this diagram artifact.")
    paper_id: str = Field(..., description="Parent paper UUID.")
    page_number: int = Field(..., description="1-indexed source PDF page number.")
    caption: str = Field(
        ..., description="Figure caption or section title associated with figure."
    )
    diagram_type: str = Field(
        default=DiagramType.SYSTEM_ARCHITECTURE.value,
        description="Classified diagram type.",
    )
    confidence: float = Field(
        default=0.85, description="Detection confidence score (0.0 to 1.0)."
    )
    image_url: str = Field(
        ..., description="Web-accessible static URL to the PNG image artifact."
    )
    image_path: str = Field(
        ..., description="Absolute local filesystem path to the PNG image artifact."
    )
    width: int = Field(default=800, description="Image pixel width.")
    height: int = Field(default=600, description="Image pixel height.")
    extraction_method: str = Field(
        default="clip_render",
        description="Method used for extraction (e.g. image_block, clip_render, drawing_bbox).",
    )
    visual_validation_status: str = Field(
        default="VALID_DIAGRAM",
        description="Validation status: VALID_DIAGRAM, VALID_FIGURE, REJECTED_TEXT_CROP, EXTRACTION_FAILED",
    )


class DiagramCollection(BaseModel):
    """Collection of extracted diagrams for a document."""

    paper_id: str = Field(..., description="Parent paper UUID.")
    diagrams: List[ExtractedDiagram] = Field(
        default_factory=list, description="Extracted diagrams."
    )
    total_diagrams: int = Field(default=0, description="Total diagrams found.")
    has_visual_diagrams: bool = Field(
        default=False, description="True if at least 1 image diagram extracted."
    )
