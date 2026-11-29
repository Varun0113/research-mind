"""Tests for Enterprise Export Service — Phase 6.

Validates that the three new enterprise report methods (PDF, DOCX, CSV)
include all required sections and handle the absence of architecture/conclusion data.
"""

import io
import csv

import pytest

from app.models.analysis import (
    AnalysisMetadata,
    AnalysisResult,
    ExtractedSummary,
    KeywordItem,
    RankedSentence,
    StatisticsResult,
    TopicItem,
    WordFreqItem,
)
from app.models.architecture import ArchitectureAnalysis, ArchitectureSection
from app.models.conclusion import ConclusionAnalysis, ConclusionSection
from app.services.export_service import ExportService


# ─── Fixtures ─────────────────────────────────────────────────────────────────


@pytest.fixture
def minimal_analysis() -> AnalysisResult:
    """Minimal AnalysisResult with no architecture or conclusion data."""
    return AnalysisResult(
        paper_id="test-paper-001",
        title="Test Paper: NLP Methods",
        page_count=5,
        word_count=1500,
        sentence_count=60,
        token_count=1800,
        summary="This is the test summary sentence one. This is sentence two. This is sentence three.",
        keywords=[
            KeywordItem(keyword="neural network", score=0.12),
            KeywordItem(keyword="attention", score=0.09),
            KeywordItem(keyword="transformer", score=0.08),
        ],
        entities={"ORG": ["MIT", "Google"], "PERSON": ["Smith", "Jones"]},
        pos_distribution={"NOUN": 450, "VERB": 200, "ADJ": 150},
        topics=[
            TopicItem(topic_id=0, keywords=["neural", "deep", "learning"], weight=0.35),
        ],
        top_words=[
            WordFreqItem(word="model", count=45),
            WordFreqItem(word="result", count=30),
        ],
        statistics=StatisticsResult(
            word_count=1500,
            unique_words=600,
            sentence_count=60,
            token_count=1800,
            paragraph_count=15,
            avg_sentence_length=25.0,
            reading_time_minutes=7.5,
            lexical_diversity=0.40,
        ),
        sections={"Abstract": "We present a new method.", "Conclusion": "Results are strong."},
        metadata=AnalysisMetadata(
            paper_id="test-paper-001",
            title="Test Paper: NLP Methods",
            page_count=5,
            processing_time_ms=1200,
            upload_timestamp="2025-01-01T00:00:00",
        ),
        processing_time_ms=1200,
    )


@pytest.fixture
def rich_analysis(minimal_analysis: AnalysisResult) -> AnalysisResult:
    """AnalysisResult with full architecture and conclusion analysis."""
    extracted = ExtractedSummary(
        summary_text="First selected sentence. Second selected sentence.",
        selected_sentences=[
            RankedSentence(sentence_index=0, sentence_rank=1, summary_score=0.42, text="First selected sentence."),
            RankedSentence(sentence_index=2, sentence_rank=2, summary_score=0.31, text="Second selected sentence."),
        ],
        sentence_count=2,
        processing_time_ms=45,
        algorithm="tfidf",
    )
    arch = ArchitectureAnalysis(
        sections=[
            ArchitectureSection(
                title="System Architecture",
                section="Architecture",
                page_number=2,
                paragraph="The system uses a three-tier microservice architecture.",
                confidence=0.88,
            ),
            ArchitectureSection(
                title="Methodology",
                section="Methodology",
                page_number=3,
                paragraph="We employ TF-IDF with LDA topic modeling.",
                confidence=0.75,
            ),
        ],
        has_architecture=True,
        diagram_descriptions=["Figure 1 shows the block diagram of the encoder-decoder model."],
        processing_time_ms=12,
    )
    conc = ConclusionAnalysis(
        conclusion="We demonstrate state-of-the-art performance on all benchmarks.",
        future_scope="Future work will extend to video understanding.",
        limitations="The approach requires large labeled datasets.",
        research_contribution="This paper proposes a novel attention mechanism.",
        main_takeaways=[
            "Our model achieves 96% accuracy.",
            "We significantly outperform prior baselines.",
            "The proposed framework is computationally efficient.",
        ],
        top_key_points=[
            "State-of-the-art results confirmed across 5 datasets.",
        ],
        keywords_from_conclusion=["performance", "accuracy", "benchmark", "novel"],
        has_conclusion=True,
        detected_sections=[
            ConclusionSection(section_key="Conclusion", content="We demonstrate...", word_count=9),
            ConclusionSection(section_key="Future Work", content="Future work...", word_count=7),
        ],
        processing_time_ms=8,
    )
    minimal_analysis.extracted_summary = extracted
    minimal_analysis.architecture_analysis = arch
    minimal_analysis.conclusion_analysis = conc
    return minimal_analysis


@pytest.fixture
def service() -> ExportService:
    """Return a fresh ExportService instance."""
    return ExportService()


# ─── Enterprise CSV Tests ─────────────────────────────────────────────────────


class TestEnterpriseCSV:
    """Tests for generate_enterprise_csv()."""

    def test_returns_stringio(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        assert isinstance(result, io.StringIO)

    def test_csv_contains_cover_page(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "COVER PAGE" in content
        assert "ResearchMind NLP Studio" in content

    def test_csv_contains_keywords(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "TOP KEYWORDS" in content
        assert "neural network" in content

    def test_csv_contains_named_entities(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "NAMED ENTITIES" in content
        assert "MIT" in content

    def test_csv_contains_architecture_no_data(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "ARCHITECTURE ANALYSIS" in content
        assert "No architecture-related content detected" in content

    def test_csv_contains_architecture_with_data(self, service: ExportService, rich_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(rich_analysis)
        content = result.read()
        assert "ARCHITECTURE ANALYSIS" in content
        assert "Architecture" in content

    def test_csv_contains_conclusion_no_data(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "CONCLUSION ANALYSIS" in content
        assert "No conclusion-related content detected" in content

    def test_csv_contains_conclusion_with_data(self, service: ExportService, rich_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(rich_analysis)
        content = result.read()
        assert "CONCLUSION ANALYSIS" in content
        assert "state-of-the-art" in content

    def test_csv_contains_takeaways(self, service: ExportService, rich_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(rich_analysis)
        content = result.read()
        assert "TOP KEY TAKEAWAYS" in content
        assert "96% accuracy" in content

    def test_csv_contains_nlp_statistics(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "NLP STATISTICS" in content
        assert "Total Tokens" in content

    def test_csv_contains_appendix(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        assert "APPENDIX" in content
        assert "Enterprise" in content

    def test_csv_contains_extractive_summary_with_metadata(
        self, service: ExportService, rich_analysis: AnalysisResult
    ) -> None:
        result = service.generate_enterprise_csv(rich_analysis)
        content = result.read()
        assert "EXECUTIVE SUMMARY" in content
        assert "TF-IDF Sentence Ranking" in content

    def test_csv_is_valid_parseable(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_csv(minimal_analysis)
        content = result.read()
        # Should be valid CSV (at least parseable without errors)
        reader = csv.reader(io.StringIO(content))
        rows = list(reader)
        assert len(rows) > 10  # Should have many rows


# ─── Enterprise PDF Tests ─────────────────────────────────────────────────────


class TestEnterprisePDF:
    """Tests for generate_enterprise_pdf()."""

    def test_returns_bytes_io(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_pdf(minimal_analysis)
        assert isinstance(result, io.BytesIO)

    def test_pdf_is_non_empty(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_pdf(minimal_analysis)
        content = result.read()
        assert len(content) > 1000  # Real PDF has substantial size

    def test_pdf_has_pdf_signature(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_pdf(minimal_analysis)
        content = result.read()
        # PDFs start with %PDF
        assert content[:4] == b"%PDF"

    def test_pdf_with_rich_analysis(self, service: ExportService, rich_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_pdf(rich_analysis)
        content = result.read()
        assert len(content) > 1000

    def test_pdf_with_empty_architecture(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        # Should not raise when architecture_analysis is None
        result = service.generate_enterprise_pdf(minimal_analysis)
        assert isinstance(result, io.BytesIO)


# ─── Enterprise DOCX Tests ────────────────────────────────────────────────────


class TestEnterpriseDocx:
    """Tests for generate_enterprise_docx()."""

    def test_returns_bytes_io(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_docx(minimal_analysis)
        assert isinstance(result, io.BytesIO)

    def test_docx_is_non_empty(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_docx(minimal_analysis)
        content = result.read()
        assert len(content) > 1000

    def test_docx_has_zip_signature(self, service: ExportService, minimal_analysis: AnalysisResult) -> None:
        """DOCX files are ZIP archives — check for ZIP magic bytes."""
        result = service.generate_enterprise_docx(minimal_analysis)
        content = result.read()
        # ZIP files start with PK (0x50, 0x4B)
        assert content[:2] == b"PK"

    def test_docx_with_rich_analysis(self, service: ExportService, rich_analysis: AnalysisResult) -> None:
        result = service.generate_enterprise_docx(rich_analysis)
        content = result.read()
        assert len(content) > 1000
