"""Tests for Phase 5 — Visualization Service & API."""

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
from app.services.visualization_service import visualization_service
from app.store import analysis_store, comparison_store

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_stores():
    """Clear stores before each test."""
    analysis_store.clear()
    comparison_store.clear()
    yield
    analysis_store.clear()
    comparison_store.clear()


def create_sample_analysis(paper_id: str = "vis-paper-100") -> AnalysisResult:
    """Helper to create sample AnalysisResult."""
    stats = StatisticsResult(
        word_count=1800,
        unique_words=560,
        sentence_count=85,
        token_count=2100,
        paragraph_count=14,
        avg_sentence_length=21.1,
        reading_time_minutes=9.0,
        lexical_diversity=0.31,
    )
    meta = AnalysisMetadata(
        paper_id=paper_id,
        title="Visualization Pipelines for Scientific Knowledge Graphs",
        page_count=6,
        processing_time_ms=180,
        upload_timestamp="2026-07-30T10:00:00Z",
    )
    return AnalysisResult(
        paper_id=paper_id,
        title="Visualization Pipelines for Scientific Knowledge Graphs",
        page_count=6,
        word_count=1800,
        sentence_count=85,
        token_count=2100,
        summary="Interactive visualizations enhance human understanding of complex NLP analytical models and topic clusters.",
        keywords=[
            KeywordItem(keyword="visualization", score=0.88),
            KeywordItem(keyword="knowledge graphs", score=0.79),
            KeywordItem(keyword="interactive UI", score=0.65),
        ],
        entities={"ORG": ["IEEE", "ACM"], "LOCATION": ["New York"]},
        pos_distribution={"NOUN": 500, "VERB": 220, "ADJ": 130, "ADV": 45},
        topics=[
            TopicItem(topic_id=0, keywords=["visualization", "chart", "graphs"]),
            TopicItem(topic_id=1, keywords=["data", "rendering", "performance"]),
        ],
        top_words=[
            WordFreqItem(word="visualization", count=62),
            WordFreqItem(word="graph", count=41),
        ],
        statistics=stats,
        sections={"Abstract": "Interactive visualizations..."},
        metadata=meta,
        processing_time_ms=180,
    )


def test_visualization_service_data_shapes():
    """Test data shapes produced by VisualizationService methods."""
    analysis = create_sample_analysis()

    # Word Frequency
    word_freq = visualization_service.get_word_frequency_data(analysis)
    assert isinstance(word_freq, list)
    assert len(word_freq) > 0
    assert "word" in word_freq[0] and "count" in word_freq[0]

    # Keyword Scores
    keywords = visualization_service.get_keyword_data(analysis)
    assert isinstance(keywords, list)
    assert len(keywords) > 0
    assert "keyword" in keywords[0] and "score" in keywords[0]

    # POS Distribution
    pos_data = visualization_service.get_pos_data(analysis)
    assert isinstance(pos_data, list)
    assert len(pos_data) > 0
    assert "pos" in pos_data[0] and "percentage" in pos_data[0]

    # Topics
    topic_data = visualization_service.get_topic_data(analysis)
    assert isinstance(topic_data, list)
    assert len(topic_data) == 2

    # Stats Overview
    stats_data = visualization_service.get_statistics_overview(analysis)
    assert isinstance(stats_data, dict)
    assert stats_data["paper_id"] == analysis.paper_id
    assert stats_data["word_count"] == 1800


def test_get_visualization_api_endpoints():
    """Test GET /api/visualize/{paper_id} for various chart query parameters."""
    analysis = create_sample_analysis("vis-api-paper-1")
    analysis_store[analysis.paper_id] = analysis

    # 1. Word frequency chart
    res_wf = client.get(f"/api/visualize/{analysis.paper_id}?chart=word_freq")
    assert res_wf.status_code == 200
    data_wf = res_wf.json()
    assert data_wf["chart_type"] == "word_freq"
    assert len(data_wf["data"]) > 0

    # 2. Keywords chart
    res_kw = client.get(f"/api/visualize/{analysis.paper_id}?chart=keywords")
    assert res_kw.status_code == 200
    assert res_kw.json()["chart_type"] == "keywords"

    # 3. POS distribution chart
    res_pos = client.get(f"/api/visualize/{analysis.paper_id}?chart=pos")
    assert res_pos.status_code == 200
    assert res_pos.json()["chart_type"] == "pos"

    # 4. Topic distribution chart
    res_topics = client.get(f"/api/visualize/{analysis.paper_id}?chart=topics")
    assert res_topics.status_code == 200
    assert res_topics.json()["chart_type"] == "topics"

    # 5. Stats overview
    res_stats = client.get(f"/api/visualize/{analysis.paper_id}?chart=stats")
    assert res_stats.status_code == 200
    assert res_stats.json()["chart_type"] == "stats"


def test_get_visualization_api_invalid_chart():
    """Test GET /api/visualize/{paper_id} with invalid chart parameter."""
    analysis = create_sample_analysis("vis-api-invalid-1")
    analysis_store[analysis.paper_id] = analysis

    response = client.get(
        f"/api/visualize/{analysis.paper_id}?chart=invalid_chart_type"
    )
    assert response.status_code == 400
    assert "invalid chart type" in response.json()["detail"].lower()
