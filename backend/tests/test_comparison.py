"""Unit & Integration Tests for Phase 4 — Comparison Workspace.

Tests:
1. SimilarityEngine (Jaccard, Cosine, Semantic fallback)
2. ComparisonService (same paper error, missing paper error, full compare)
3. Comparison API router POST /api/compare (200, 400, 404, alias handling)
"""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.analysis import (
    AnalysisMetadata,
    AnalysisResult,
    KeywordItem,
    StatisticsResult,
    TopicItem,
    WordFreqItem,
)
from app.nlp.similarity import SimilarityEngine
from app.services.comparison_service import comparison_service
from app.store import PaperRecord, analysis_store, paper_store

client = TestClient(app)


# ─── Fixtures & Helpers ──────────────────────────────────────────────────────


@pytest.fixture(autouse=True)
def reset_stores():
    """Clear in-memory stores before each test."""
    paper_store.clear()
    analysis_store.clear()
    yield
    paper_store.clear()
    analysis_store.clear()


def create_sample_paper(
    paper_id: str,
    title: str,
    text: str,
    keywords: list,
) -> AnalysisResult:
    """Helper to populate paper_store and analysis_store."""
    p_record = PaperRecord(
        paper_id=paper_id,
        filename=f"{paper_id}.pdf",
        title=title,
        raw_text=text,
        clean_text=text,
        page_count=5,
        word_count=len(text.split()),
        character_count=len(text),
    )
    paper_store[paper_id] = p_record

    stats = StatisticsResult(
        word_count=len(text.split()),
        unique_words=len(set(text.split())),
        sentence_count=3,
        token_count=len(text.split()),
        paragraph_count=1,
        avg_sentence_length=15.0,
        reading_time_minutes=1.0,
        lexical_diversity=0.8,
    )

    meta = AnalysisMetadata(
        paper_id=paper_id,
        title=title,
        page_count=5,
        processing_time_ms=100,
        upload_timestamp="2026-07-30T10:00:00",
    )

    analysis = AnalysisResult(
        paper_id=paper_id,
        title=title,
        page_count=5,
        word_count=len(text.split()),
        sentence_count=3,
        token_count=len(text.split()),
        summary=f"Summary for {title}. Extractive sentences overview.",
        keywords=[
            KeywordItem(keyword=kw, score=0.9 - idx * 0.1)
            for idx, kw in enumerate(keywords)
        ],
        entities={"ORG": ["Google", "DeepMind"], "PERSON": ["Turing"]},
        pos_distribution={"NOUN": 20, "VERB": 10, "ADJ": 5},
        topics=[
            TopicItem(topic_id=0, keywords=keywords[:2], weight=1.0),
            TopicItem(topic_id=1, keywords=keywords[2:4], weight=0.8),
        ],
        top_words=[WordFreqItem(word=kw, count=5) for kw in keywords],
        statistics=stats,
        sections={
            "Abstract": "Abstract content",
            "Introduction": "Intro content",
        },
        metadata=meta,
        processing_time_ms=100,
    )

    analysis_store[paper_id] = analysis
    return analysis


# ─── 1. Unit Tests: SimilarityEngine ─────────────────────────────────────────


def test_jaccard_similarity():
    """Test Jaccard similarity metric edge cases."""
    assert SimilarityEngine.jaccard_similarity(["a", "b"], ["a", "b"]) == 1.0
    assert SimilarityEngine.jaccard_similarity(["a", "b"], ["c", "d"]) == 0.0
    assert SimilarityEngine.jaccard_similarity(["a", "b"], ["a", "c"]) == 0.3333
    assert SimilarityEngine.jaccard_similarity([], []) == 1.0
    assert SimilarityEngine.jaccard_similarity(["a"], []) == 0.0


def test_cosine_similarity_text():
    """Test TF-IDF Cosine similarity between text strings."""
    t1 = "Machine learning and artificial intelligence algorithms."
    t2 = "Deep learning and artificial intelligence neural networks."
    t3 = "Organic farming techniques and agricultural soil quality."

    sim_high = SimilarityEngine.cosine_similarity_text(t1, t2)
    assert sim_high > 0.3

    sim_low = SimilarityEngine.cosine_similarity_text(t1, t3)
    assert sim_low < sim_high

    assert SimilarityEngine.cosine_similarity_text("Same text", "Same text") == 1.0
    assert SimilarityEngine.cosine_similarity_text("", "") == 1.0
    assert SimilarityEngine.cosine_similarity_text("Some text", "") == 0.0


def test_semantic_similarity_fallback():
    """Test automatic fallback when SentenceTransformers unavailable."""
    t1 = "Deep neural networks for image recognition."
    t2 = "Convolutional neural networks for computer vision."

    with patch.dict("sys.modules", {"sentence_transformers": None}):
        score, is_sem_used = SimilarityEngine.semantic_similarity_text(
            t1,
            t2,
        )
        assert is_sem_used is False
        assert isinstance(score, float)
        assert score > 0.0


# ─── 2. Service Tests: ComparisonService ────────────────────────────────────


def test_comparison_service_same_paper():
    """Verify ValueError when comparing a paper with itself."""
    create_sample_paper(
        "paper-1",
        "ML Paper",
        "Text sample for ML",
        ["ml", "ai"],
    )
    with pytest.raises(ValueError, match="Cannot compare a paper with itself"):
        comparison_service.compare_papers("paper-1", "paper-1")


def test_comparison_service_missing_paper():
    """Verify KeyError when paper ID is missing from analysis_store."""
    create_sample_paper(
        "paper-1",
        "ML Paper",
        "Text sample for ML",
        ["ml", "ai"],
    )
    with pytest.raises(KeyError, match="paper 'paper-2' not found"):
        comparison_service.compare_papers("paper-1", "paper-2")


def test_comparison_service_valid():
    """Test complete paper comparison between two distinct papers."""
    create_sample_paper(
        "paper-1",
        "Deep Learning Paper",
        "Deep learning and neural networks for computer vision.",
        ["deep learning", "neural networks", "vision", "ai"],
    )
    create_sample_paper(
        "paper-2",
        "Natural Language Paper",
        "Natural language processing and neural networks for text.",
        ["nlp", "neural networks", "text", "ai"],
    )

    result = comparison_service.compare_papers("paper-1", "paper-2")

    assert result.paper_1_id == "paper-1"
    assert result.paper_2_id == "paper-2"
    assert result.paper_1_title == "Deep Learning Paper"
    assert result.paper_2_title == "Natural Language Paper"

    assert result.similarity_scores.jaccard > 0.0
    assert result.similarity_scores.cosine > 0.0
    assert result.overall_score > 0.0

    kw_comp = result.keyword_comparison
    assert len(kw_comp.shared_keywords) > 0
    assert kw_comp.overlap_percentage > 0.0

    assert len(result.entity_overlap) > 0
    assert len(result.topic_alignment) > 0
    assert len(result.pos_comparison) > 0

    assert result.statistics_comparison.paper_1_word_count > 0
    assert result.statistics_comparison.paper_2_word_count > 0


# ─── 3. API Integration Tests: POST /api/compare ────────────────────────────


def test_api_compare_success():
    """Test POST /api/compare endpoint with valid paper IDs."""
    create_sample_paper(
        "p1",
        "Paper One",
        "Text for paper one content.",
        ["data", "science"],
    )
    create_sample_paper(
        "p2",
        "Paper Two",
        "Text for paper two content.",
        ["data", "analytics"],
    )

    response = client.post(
        "/api/compare",
        json={"paper_id_1": "p1", "paper_id_2": "p2"},
    )
    assert response.status_code == 200

    data = response.json()
    assert data["paper_1_id"] == "p1"
    assert data["paper_2_id"] == "p2"
    assert "similarity_scores" in data
    assert "keyword_comparison" in data
    assert "entity_overlap" in data
    assert "topic_alignment" in data


def test_api_compare_aliases():
    """Test POST /api/compare using paper_id_a and paper_id_b aliases."""
    create_sample_paper(
        "p1",
        "Paper One",
        "Text for paper one content.",
        ["data", "science"],
    )
    create_sample_paper(
        "p2",
        "Paper Two",
        "Text for paper two content.",
        ["data", "analytics"],
    )

    response = client.post(
        "/api/compare",
        json={"paper_id_a": "p1", "paper_id_b": "p2"},
    )
    assert response.status_code == 200
    assert response.json()["paper_1_id"] == "p1"


def test_api_compare_same_paper():
    """Test POST /api/compare with same paper IDs returns 400."""
    create_sample_paper(
        "p1",
        "Paper One",
        "Text content.",
        ["data"],
    )
    response = client.post(
        "/api/compare",
        json={"paper_id_1": "p1", "paper_id_2": "p1"},
    )
    assert response.status_code == 400
    assert "itself" in response.json()["detail"].lower()


def test_api_compare_not_found():
    """Test POST /api/compare with missing paper ID returns 404."""
    create_sample_paper(
        "p1",
        "Paper One",
        "Text content.",
        ["data"],
    )
    response = client.post(
        "/api/compare",
        json={"paper_id_1": "p1", "paper_id_2": "missing"},
    )
    assert response.status_code == 404
