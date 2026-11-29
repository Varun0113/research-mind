"""Tests for Phase 5 — Chat Workspace & Assistant API."""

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
from app.models.chat import ChatResponse
from app.models.comparison import (
    ComparisonResult,
    KeywordComparison,
    SimilarityScores,
    StatisticsComparison,
    SummaryComparison,
)
from app.services.chat_service import chat_service
from app.store import analysis_store, comparison_store

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_stores():
    """Clear analysis store before each test."""
    analysis_store.clear()
    comparison_store.clear()
    yield
    analysis_store.clear()
    comparison_store.clear()


def create_sample_analysis(paper_id: str = "test-paper-chat-123") -> AnalysisResult:
    """Helper to construct a mock AnalysisResult object."""
    stats = StatisticsResult(
        word_count=1200,
        unique_words=420,
        sentence_count=60,
        token_count=1500,
        paragraph_count=10,
        avg_sentence_length=20.0,
        reading_time_minutes=6.0,
        lexical_diversity=0.35,
    )
    meta = AnalysisMetadata(
        paper_id=paper_id,
        title="Natural Language Processing in Healthcare",
        page_count=5,
        processing_time_ms=145,
        upload_timestamp="2026-07-30T10:00:00Z",
    )
    return AnalysisResult(
        paper_id=paper_id,
        title="Natural Language Processing in Healthcare",
        page_count=5,
        word_count=1200,
        sentence_count=60,
        token_count=1500,
        summary="This paper explores NLP applications in electronic health records. Machine learning models extract medical entities and assist clinical decision making.",
        keywords=[
            KeywordItem(keyword="electronic health records", score=0.85),
            KeywordItem(keyword="clinical decision making", score=0.72),
            KeywordItem(keyword="machine learning", score=0.68),
            KeywordItem(keyword="entity recognition", score=0.55),
        ],
        entities={
            "ORG": ["Google Health", "Stanford Medicine"],
            "PERSON": ["Dr. Alice Smith", "Dr. Bob Jones"],
            "DATE": ["2026"],
            "GPE": ["California", "USA"],
        },
        pos_distribution={"NOUN": 350, "VERB": 180, "ADJ": 95, "ADV": 30},
        topics=[
            TopicItem(topic_id=0, keywords=["health", "records", "data"]),
            TopicItem(topic_id=1, keywords=["model", "accuracy", "prediction"]),
        ],
        top_words=[
            WordFreqItem(word="health", count=45),
            WordFreqItem(word="clinical", count=32),
            WordFreqItem(word="model", count=28),
        ],
        statistics=stats,
        sections={"Abstract": "This paper explores...", "Conclusion": "In summary..."},
        metadata=meta,
        processing_time_ms=145,
    )


def test_chat_service_summary_query():
    """Test summary lookup query in ChatService."""
    analysis = create_sample_analysis()
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="Give me a summary of this paper",
        analysis=analysis,
    )
    assert isinstance(res, ChatResponse)
    assert res.intent == "summary_lookup"
    assert "Executive Summary" in res.answer
    assert analysis.summary in res.answer


def test_chat_service_keyword_query():
    """Test keyword lookup query in ChatService."""
    analysis = create_sample_analysis()
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="What are the top keywords?",
        analysis=analysis,
    )
    assert res.intent == "keyword_lookup"
    assert "electronic health records" in res.answer


def test_chat_service_entity_query():
    """Test entity lookup query in ChatService."""
    analysis = create_sample_analysis()
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="What named entities were found in this paper?",
        analysis=analysis,
    )
    assert res.intent == "entity_lookup"
    assert "Stanford Medicine" in res.answer or "Google Health" in res.answer


def test_chat_service_empty_entity_query():
    """Test entity lookup when entities dict is empty."""
    analysis = create_sample_analysis("empty-ents-1")
    analysis.entities = {}
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="List all NER entities",
        analysis=analysis,
    )
    assert res.intent == "entity_lookup"
    assert "No named entities" in res.answer


def test_chat_service_topic_query():
    """Test topic lookup query in ChatService."""
    analysis = create_sample_analysis()
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="What are the main topics?",
        analysis=analysis,
    )
    assert res.intent == "topic_lookup"
    assert "Topic #1" in res.answer


def test_chat_service_stats_query():
    """Test statistics lookup query in ChatService."""
    analysis = create_sample_analysis()
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="What are the document word count statistics?",
        analysis=analysis,
    )
    assert res.intent == "statistics_lookup"
    assert "1,200" in res.answer or "1200" in res.answer


def test_chat_service_comparison_query():
    """Test comparison lookup in ChatService when ComparisonResult is passed."""
    analysis = create_sample_analysis("comp-chat-1")
    comp = ComparisonResult(
        paper_1_id="comp-chat-1",
        paper_2_id="comp-chat-2",
        paper_1_title="Paper 1",
        paper_2_title="Paper 2",
        similarity_scores=SimilarityScores(
            jaccard=0.8, cosine=0.9, semantic=0.85, is_semantic_used=True, overall=0.85
        ),
        keyword_comparison=KeywordComparison(
            shared_keywords=["health", "data"],
            unique_to_paper_1=["nlp"],
            unique_to_paper_2=["cv"],
            overlap_percentage=50.0,
        ),
        entity_overlap=[],
        topic_alignment=[],
        pos_comparison=[],
        statistics_comparison=StatisticsComparison(
            paper_1_word_count=100,
            paper_2_word_count=200,
            paper_1_sentence_count=10,
            paper_2_sentence_count=20,
            word_count_diff=100,
            sentence_count_diff=10,
        ),
        section_comparison=[],
        summary_comparison=SummaryComparison(
            paper_1_summary="Summary 1", paper_2_summary="Summary 2"
        ),
        overall_score=0.85,
    )
    res = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="How does this paper compare with paper 2?",
        analysis=analysis,
        comparison=comp,
    )
    assert res.intent == "comparison_lookup"
    assert "Paper Comparison" in res.answer


def test_chat_service_content_search_and_fallback():
    """Test text search and fallback query handling in ChatService."""
    analysis = create_sample_analysis("search-chat-1")

    # Matching sentence search
    res_search = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="Find sentences discussing decision making",
        analysis=analysis,
    )
    assert res_search.intent == "content_lookup"

    # Fallback search
    res_fallback = chat_service.process_query(
        paper_id=analysis.paper_id,
        query="xyzqvw random non-matching query",
        analysis=analysis,
    )
    assert res_fallback.intent == "general_lookup"


def test_post_chat_api_success():
    """Test POST /api/chat endpoint returning HTTP 200."""
    analysis = create_sample_analysis("chat-api-paper-1")
    analysis_store[analysis.paper_id] = analysis

    req_body = {
        "paper_id": analysis.paper_id,
        "query": "Tell me about the executive summary of this paper",
        "history": [],
    }

    response = client.post("/api/chat", json=req_body)
    assert response.status_code == 200

    data = response.json()
    assert data["paper_id"] == analysis.paper_id
    assert data["intent"] == "summary_lookup"
    assert "Executive Summary" in data["answer"]


def test_post_chat_api_not_found():
    """Test POST /api/chat returning HTTP 404 for missing paper ID."""
    req_body = {
        "paper_id": "nonexistent-paper-id",
        "query": "What is this paper about?",
    }
    response = client.post("/api/chat", json=req_body)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
