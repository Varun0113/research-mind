"""Pydantic schemas for Export Engine — Phase 5.

Defines export formats and request/response parameters for
PDF, CSV, and DOCX document downloads.
Rule API-02: Pydantic models for all inputs and outputs.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ExportFormat(str, Enum):
    """Supported export file formats."""

    PDF = "pdf"
    CSV = "csv"
    DOCX = "docx"
    JSON = "json"



class ExportRequest(BaseModel):
    """Export request parameters."""

    paper_id: str = Field(..., description="UUID of the paper to export")
    format: ExportFormat = Field(ExportFormat.PDF, description="Target export format")
    include_comparison: Optional[bool] = Field(
        False, description="Whether to append comparison data if available"
    )
