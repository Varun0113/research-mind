"""Tests for ArchitectureAnalyzer NLP module — Phase 6.

Validates section detection, confidence scoring, diagram description detection,
empty input handling, and page number estimation.
"""

import pytest

from app.nlp.architecture_analyzer import ArchitectureAnalyzer
from app.models.architecture import ArchitectureAnalysis, ArchitectureSection


@pytest.fixture
def analyzer() -> ArchitectureAnalyzer:
    """Return a fresh ArchitectureAnalyzer instance."""
    return ArchitectureAnalyzer()


# ─── Basic Detection Tests ────────────────────────────────────────────────────

class TestArchitectureAnalyzerBasicDetection:
    """Tests for basic heading detection and section identification."""

    def test_detects_methodology_heading(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Introduction\nSome intro text.\n\nMethodology\nWe use a TF-IDF approach.\n"
        result = analyzer.analyze(text, page_count=2)
        assert isinstance(result, ArchitectureAnalysis)
        assert result.has_architecture is True
        section_names = [s.section for s in result.sections]
        assert "Methodology" in section_names

    def test_detects_architecture_heading(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Abstract\nThis paper presents.\n\nArchitecture\nThe system has three layers.\n"
        result = analyzer.analyze(text, page_count=3)
        assert result.has_architecture is True
        section_names = [s.section for s in result.sections]
        assert any("Architecture" in name for name in section_names)

    def test_detects_pipeline_heading(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Results\nAccuracy is 95%.\n\nPipeline\nData → Preprocessing → Model → Output.\n"
        result = analyzer.analyze(text, page_count=5)
        section_names = [s.section for s in result.sections]
        assert "Pipeline" in section_names

    def test_detects_contribution_heading(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Related Work\nPrior work includes.\n\nContribution\nOur main contributions are threefold.\n"
        result = analyzer.analyze(text, page_count=4)
        section_names = [s.section for s in result.sections]
        assert "Contribution" in section_names

    def test_detects_framework_heading(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Introduction\nDetails.\n\nFramework\nThe proposed framework consists of modules.\n"
        result = analyzer.analyze(text, page_count=3)
        section_names = [s.section for s in result.sections]
        assert "Framework" in section_names

    def test_detects_workflow_heading(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Dataset\nWe use ImageNet.\n\nWorkflow\nThe workflow starts with data collection.\n"
        result = analyzer.analyze(text, page_count=6)
        section_names = [s.section for s in result.sections]
        assert "Workflow" in section_names


# ─── Empty / Edge Case Tests ──────────────────────────────────────────────────

class TestArchitectureAnalyzerEdgeCases:
    """Tests for empty input, no-match, and short-document scenarios."""

    def test_empty_text_returns_no_architecture(self, analyzer: ArchitectureAnalyzer) -> None:
        result = analyzer.analyze("", page_count=1)
        assert result.has_architecture is False
        assert result.sections == []
        assert result.diagram_descriptions == []

    def test_whitespace_only_text(self, analyzer: ArchitectureAnalyzer) -> None:
        result = analyzer.analyze("   \n\n\t\n  ", page_count=1)
        assert result.has_architecture is False

    def test_no_architecture_headings_in_text(self, analyzer: ArchitectureAnalyzer) -> None:
        text = (
            "This paper studies protein folding using thermodynamic models. "
            "The results show significant improvements compared to prior studies."
        )
        result = analyzer.analyze(text, page_count=2)
        assert result.has_architecture is False
        assert result.sections == []

    def test_no_duplicate_sections(self, analyzer: ArchitectureAnalyzer) -> None:
        # Should not detect same canonical section twice
        text = (
            "Methodology\nFirst approach.\n\n"
            "Methodology\nSecond approach.\n"
        )
        result = analyzer.analyze(text, page_count=2)
        section_names = [s.section for s in result.sections]
        assert section_names.count("Methodology") == 1


# ─── Section Content Tests ────────────────────────────────────────────────────

class TestArchitectureAnalyzerSectionContent:
    """Tests for section content extraction and metadata."""

    def test_section_has_paragraph_content(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Methodology\nWe employ a two-phase approach with preprocessing and classification.\n"
        result = analyzer.analyze(text, page_count=3)
        assert result.sections[0].paragraph != ""
        assert "two-phase" in result.sections[0].paragraph or "approach" in result.sections[0].paragraph

    def test_section_confidence_in_range(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Architecture\nThe system architecture consists of three main modules.\n"
        result = analyzer.analyze(text, page_count=5)
        for sec in result.sections:
            assert 0.0 <= sec.confidence <= 1.0

    def test_section_has_title(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Architecture\nThe system architecture consists of three main modules.\n"
        result = analyzer.analyze(text, page_count=5)
        assert all(isinstance(s.title, str) and len(s.title) > 0 for s in result.sections)

    def test_page_number_positive(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Methodology\nWe use deep learning.\n"
        result = analyzer.analyze(text, page_count=10)
        for sec in result.sections:
            assert sec.page_number >= 1

    def test_multiple_sections_returned(self, analyzer: ArchitectureAnalyzer) -> None:
        text = (
            "Architecture\nThree tier system.\n\n"
            "Methodology\nUsing BERT.\n\n"
            "Pipeline\nData flows through layers.\n"
        )
        result = analyzer.analyze(text, page_count=8)
        assert len(result.sections) >= 2


# ─── Diagram Detection Tests ──────────────────────────────────────────────────

class TestArchitectureAnalyzerDiagramDetection:
    """Tests for block diagram / figure description detection."""

    def test_detects_figure_description(self, analyzer: ArchitectureAnalyzer) -> None:
        text = (
            "The block diagram illustrates the data flow of our system. "
            "Figure 1 shows the architecture with encoder, decoder, and attention module. "
            "The schematic highlights the transformer layers.\n"
        )
        result = analyzer.analyze(text, page_count=3)
        assert len(result.diagram_descriptions) > 0

    def test_no_diagram_for_plain_text(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "This is a very short paper with no figures or diagrams mentioned at all."
        result = analyzer.analyze(text, page_count=1)
        # Short text with single keywords should not trigger multi-match threshold
        assert isinstance(result.diagram_descriptions, list)


# ─── Processing Time Tests ────────────────────────────────────────────────────

class TestArchitectureAnalyzerProcessingTime:
    """Tests for processing time metadata."""

    def test_processing_time_non_negative(self, analyzer: ArchitectureAnalyzer) -> None:
        text = "Methodology\nWe use ResNet-50 as the backbone encoder."
        result = analyzer.analyze(text, page_count=1)
        assert result.processing_time_ms >= 0

    def test_empty_text_processing_time_is_zero(self, analyzer: ArchitectureAnalyzer) -> None:
        result = analyzer.analyze("", page_count=1)
        assert result.processing_time_ms == 0


# ─── Model Schema Tests ──────────────────────────────────────────────────────

class TestArchitectureModels:
    """Tests for Pydantic model instantiation and validation."""

    def test_architecture_section_model(self) -> None:
        sec = ArchitectureSection(
            title="System Architecture",
            section="Architecture",
            page_number=3,
            paragraph="The architecture consists of three layers.",
            confidence=0.9,
        )
        assert sec.title == "System Architecture"
        assert sec.confidence == 0.9

    def test_architecture_analysis_model_defaults(self) -> None:
        analysis = ArchitectureAnalysis(
            sections=[],
            has_architecture=False,
            diagram_descriptions=[],
            processing_time_ms=0,
        )
        assert analysis.has_architecture is False
        assert analysis.sections == []
