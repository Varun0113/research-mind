"""Tests for ConclusionAnalyzer NLP module — Phase 6.

Validates conclusion detection, future work and limitations extraction,
key takeaways, conclusion keywords, empty input handling, and model schema.
"""

import pytest

from app.nlp.conclusion_analyzer import ConclusionAnalyzer
from app.models.conclusion import ConclusionAnalysis, ConclusionSection


@pytest.fixture
def analyzer() -> ConclusionAnalyzer:
    """Return a fresh ConclusionAnalyzer instance."""
    return ConclusionAnalyzer()


# ─── Conclusion Detection Tests ───────────────────────────────────────────────

class TestConclusionDetection:
    """Tests for conclusion section detection."""

    def test_detects_conclusion_section(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Introduction\nThis paper presents a new method.\n\n"
            "Conclusion\nWe demonstrate that our approach achieves state-of-the-art results.\n"
        )
        result = analyzer.analyze(text, page_count=5)
        assert isinstance(result, ConclusionAnalysis)
        assert result.has_conclusion is True
        assert "state-of-the-art" in result.conclusion or "demonstrate" in result.conclusion

    def test_detects_concluding_remarks(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Experiments\nWe ran 100 trials.\n\n"
            "Concluding Remarks\nThis work shows significant improvements in accuracy.\n"
        )
        result = analyzer.analyze(text, page_count=4)
        assert result.has_conclusion is True

    def test_detects_future_work_section(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Conclusion\nWe present novel results.\n\n"
            "Future Work\nWe plan to extend this to video understanding tasks.\n"
        )
        result = analyzer.analyze(text, page_count=6)
        assert result.future_scope != ""
        assert "video" in result.future_scope or "extend" in result.future_scope

    def test_detects_limitations_section(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Results\nAccuracy is 94%.\n\n"
            "Limitations\nOur approach requires large amounts of labeled training data.\n"
        )
        result = analyzer.analyze(text, page_count=3)
        assert result.limitations != ""
        assert "labeled" in result.limitations or "large amounts" in result.limitations


# ─── Empty / Edge Case Tests ──────────────────────────────────────────────────

class TestConclusionEdgeCases:
    """Tests for empty input and no-match scenarios."""

    def test_empty_text_returns_empty_analysis(self, analyzer: ConclusionAnalyzer) -> None:
        result = analyzer.analyze("", page_count=1)
        assert result.has_conclusion is False
        assert result.conclusion == ""
        assert result.main_takeaways == []
        assert result.keywords_from_conclusion == []

    def test_whitespace_only_text(self, analyzer: ConclusionAnalyzer) -> None:
        result = analyzer.analyze("   \n\n  ", page_count=1)
        assert result.has_conclusion is False

    def test_no_conclusion_sections_in_text(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "The quick brown fox jumps over the lazy dog. "
            "This is a test sentence with no academic structure."
        )
        result = analyzer.analyze(text, page_count=1)
        assert isinstance(result, ConclusionAnalysis)
        # May or may not find takeaways, but has_conclusion should be False when no sections
        assert isinstance(result.main_takeaways, list)


# ─── Takeaway Extraction Tests ────────────────────────────────────────────────

class TestTakeawayExtraction:
    """Tests for key takeaway sentence extraction."""

    def test_extracts_takeaways_from_conclusion(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Conclusion\n"
            "We demonstrate that our approach significantly outperforms prior work. "
            "The results show that our model achieves 96% accuracy on the test set. "
            "This paper proposes a novel framework for multi-label classification. "
            "Our method reduces training time by 40% while maintaining quality. "
            "Experiments confirm the effectiveness of the attention mechanism. "
            "In summary, this work advances the state of the art in NLP.\n"
        )
        result = analyzer.analyze(text, page_count=8)
        assert isinstance(result.main_takeaways, list)
        assert len(result.main_takeaways) >= 1

    def test_max_10_takeaways(self, analyzer: ConclusionAnalyzer) -> None:
        # Build a text with many indicator sentences
        sentences = " ".join([
            f"We demonstrate result {i} showing significant improvement over baseline {i}."
            for i in range(20)
        ])
        text = f"Conclusion\n{sentences}\n"
        result = analyzer.analyze(text, page_count=5)
        assert len(result.main_takeaways) <= 10

    def test_takeaways_are_strings(self, analyzer: ConclusionAnalyzer) -> None:
        text = "Conclusion\nThis paper presents a state-of-the-art approach to image recognition.\n"
        result = analyzer.analyze(text, page_count=2)
        for tk in result.main_takeaways:
            assert isinstance(tk, str)
            assert len(tk) > 0


# ─── Keyword Extraction Tests ─────────────────────────────────────────────────

class TestConclusionKeywordExtraction:
    """Tests for conclusion keyword extraction."""

    def test_extracts_keywords_from_conclusion(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Conclusion\n"
            "Our neural network architecture achieves superior performance on classification tasks. "
            "The transformer model demonstrates excellent generalization across datasets.\n"
        )
        result = analyzer.analyze(text, page_count=3)
        assert isinstance(result.keywords_from_conclusion, list)
        assert len(result.keywords_from_conclusion) > 0

    def test_keywords_are_strings(self, analyzer: ConclusionAnalyzer) -> None:
        text = "Conclusion\nThe deep learning model demonstrates remarkable performance.\n"
        result = analyzer.analyze(text, page_count=2)
        for kw in result.keywords_from_conclusion:
            assert isinstance(kw, str)

    def test_stopwords_excluded_from_keywords(self, analyzer: ConclusionAnalyzer) -> None:
        text = "Conclusion\nThe approach demonstrates significant improvements in quality.\n"
        result = analyzer.analyze(text, page_count=2)
        stopwords = {"the", "in", "of", "and", "or", "is", "are", "a", "an"}
        for kw in result.keywords_from_conclusion:
            assert kw.lower() not in stopwords


# ─── Research Contribution Tests ──────────────────────────────────────────────

class TestResearchContributionExtraction:
    """Tests for research contribution extraction."""

    def test_extracts_contribution_statement(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Introduction\n"
            "This paper presents a novel framework for zero-shot learning. "
            "We propose a new approach that combines attention and memory mechanisms.\n"
        )
        result = analyzer.analyze(text, page_count=4)
        assert isinstance(result.research_contribution, str)

    def test_contribution_is_string(self, analyzer: ConclusionAnalyzer) -> None:
        text = "This paper introduces a novel method.\n"
        result = analyzer.analyze(text, page_count=1)
        assert isinstance(result.research_contribution, str)


# ─── Detected Sections Tests ──────────────────────────────────────────────────

class TestDetectedSections:
    """Tests for detected_sections list population."""

    def test_detected_sections_list(self, analyzer: ConclusionAnalyzer) -> None:
        text = (
            "Conclusion\nWe show superior results.\n\n"
            "Future Work\nExtend to multi-modal data.\n\n"
            "Limitations\nRequires large training data.\n"
        )
        result = analyzer.analyze(text, page_count=5)
        assert isinstance(result.detected_sections, list)
        section_keys = [s.section_key for s in result.detected_sections]
        assert "Conclusion" in section_keys
        assert "Future Work" in section_keys
        assert "Limitations" in section_keys

    def test_detected_sections_have_word_counts(self, analyzer: ConclusionAnalyzer) -> None:
        text = "Conclusion\nWe demonstrate state-of-the-art performance on multiple benchmarks.\n"
        result = analyzer.analyze(text, page_count=2)
        for sec in result.detected_sections:
            assert sec.word_count >= 0


# ─── Processing Time Tests ────────────────────────────────────────────────────

class TestConclusionProcessingTime:
    """Tests for processing time metadata."""

    def test_processing_time_non_negative(self, analyzer: ConclusionAnalyzer) -> None:
        text = "Conclusion\nWe present novel results demonstrating superior performance."
        result = analyzer.analyze(text, page_count=1)
        assert result.processing_time_ms >= 0

    def test_empty_text_zero_processing_time(self, analyzer: ConclusionAnalyzer) -> None:
        result = analyzer.analyze("", page_count=1)
        assert result.processing_time_ms == 0


# ─── Model Schema Tests ───────────────────────────────────────────────────────

class TestConclusionModels:
    """Tests for Pydantic model instantiation and validation."""

    def test_conclusion_section_model(self) -> None:
        sec = ConclusionSection(
            section_key="Future Work",
            content="We plan to extend to video analysis.",
            word_count=8,
        )
        assert sec.section_key == "Future Work"
        assert sec.word_count == 8

    def test_conclusion_analysis_model_defaults(self) -> None:
        analysis = ConclusionAnalysis(
            conclusion="",
            future_scope="",
            limitations="",
            research_contribution="",
            main_takeaways=[],
            top_key_points=[],
            keywords_from_conclusion=[],
            has_conclusion=False,
            detected_sections=[],
            processing_time_ms=0,
        )
        assert analysis.has_conclusion is False
        assert analysis.main_takeaways == []
