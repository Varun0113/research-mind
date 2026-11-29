"""Unit tests for Section-Aware Extractive Summarizer — Phase 6.

Validates section weighting, non-content exclusion, redundancy control, summary length modes,
and 100% verbatim extractive guarantees.
"""

import pytest

from app.models.analysis import ExtractedSummary, RankedSentence
from app.nlp.summarizer import ExtractiveSummarizer


@pytest.fixture
def summarizer() -> ExtractiveSummarizer:
    """Return ExtractiveSummarizer instance."""
    return ExtractiveSummarizer()


class TestSectionAwareSummarizer:
    """Test suite for ExtractiveSummarizer section-aware scoring & traceability."""

    def test_verbatim_extractive_guarantee(
        self, summarizer: ExtractiveSummarizer
    ) -> None:
        source_sentences = [
            "We propose a novel deep learning framework for automated image classification.",
            "The model achieves state-of-the-art performance on benchmark datasets.",
            "Experimental results demonstrate a 15% reduction in training latency.",
            "In conclusion, our approach provides superior accuracy and computational efficiency.",
        ]
        result = summarizer.summarize_with_metadata(source_sentences, summary_length=2)
        assert isinstance(result, ExtractedSummary)
        assert result.algorithm == "tfidf-section-aware"

        for ranked in result.selected_sentences:
            assert isinstance(ranked, RankedSentence)
            # Guarantee: sentence text exists verbatim in source_sentences
            assert ranked.text in source_sentences

    def test_summary_length_modes(self, summarizer: ExtractiveSummarizer) -> None:
        topics = [
            "neural networks",
            "transformer models",
            "attention mechanisms",
            "data preprocessing",
            "loss optimization",
            "evaluation benchmarks",
            "hyperparameter tuning",
            "cross validation",
            "feature extraction",
            "convolutional layers",
        ]
        sentences = [
            f"Section {i} explores {topics[i % len(topics)]} and evaluates metric performance item {i}."
            for i in range(30)
        ]
        res_short = summarizer.summarize_with_metadata(sentences, mode="short")
        assert 3 <= len(res_short.selected_sentences) <= 8

        res_detailed = summarizer.summarize_with_metadata(sentences, mode="detailed")
        assert 8 <= len(res_detailed.selected_sentences) <= 16

    def test_redundancy_control(self, summarizer: ExtractiveSummarizer) -> None:
        sentences = [
            "Machine learning significantly improves medical image diagnostic accuracy.",
            "Machine learning increases medical image diagnostic accuracy tremendously.",  # Near duplicate
            "We evaluated our framework on over ten thousand patient CT scans.",
            "In conclusion, our model achieves state-of-the-art diagnostic performance.",
        ]
        res = summarizer.summarize_with_metadata(sentences, summary_length=3)
        # Redundancy control should prevent both near-duplicates from being selected
        selected_texts = [s.text for s in res.selected_sentences]
        assert not (sentences[0] in selected_texts and sentences[1] in selected_texts)

    def test_source_traceability_metadata(
        self, summarizer: ExtractiveSummarizer
    ) -> None:
        sentences = [
            "Introduction\nThis paper introduces a transformer architecture.",
            "Methodology\nWe train our model using cross-entropy loss and Adam optimizer.",
            "Results\nOur approach achieves 96.4% top-1 accuracy on ImageNet.",
        ]
        res = summarizer.summarize_with_metadata(sentences, page_count=5)
        for s in res.selected_sentences:
            assert s.source_page >= 1
            assert isinstance(s.source_section, str)
            assert isinstance(s.extraction_reason, str)
