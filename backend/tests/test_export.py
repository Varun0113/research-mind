"""Tests for Phase 5 — Export Engine (PDF, CSV, DOCX)."""

import io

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
from app.services.export_service import export_service
from app.store import analysis_store

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_stores():
    """Clear analysis store before each test."""
    analysis_store.clear()
    yield
    analysis_store.clear()


def create_sample_analysis(paper_id: str = "export-paper-999") -> AnalysisResult:
    """Helper to create sample AnalysisResult for testing exports."""
    stats = StatisticsResult(
        word_count=980,
        unique_words=350,
        sentence_count=45,
        token_count=1200,
        paragraph_count=8,
        avg_sentence_length=21.7,
        reading_time_minutes=4.9,
        lexical_diversity=0.36,
    )
    meta = AnalysisMetadata(
        paper_id=paper_id,
        title="Deep Learning Frameworks for Scientific Literature Analysis",
        page_count=4,
        processing_time_ms=110,
        upload_timestamp="2026-07-30T10:00:00Z",
    )
    return AnalysisResult(
        paper_id=paper_id,
        title="Deep Learning Frameworks for Scientific Literature Analysis",
        page_count=4,
        word_count=980,
        sentence_count=45,
        token_count=1200,
        summary="This report summarizes deep learning architectures applied to text analytics. The system achieves state-of-the-art results across standard benchmarks.",
        keywords=[
            KeywordItem(keyword="deep learning", score=0.91),
            KeywordItem(keyword="text analytics", score=0.84),
            KeywordItem(keyword="benchmarks", score=0.62),
        ],
        entities={
            "ORG": ["OpenAI", "Google DeepMind"],
            "PERSON": ["Geoffrey Hinton"],
        },
        pos_distribution={"NOUN": 280, "VERB": 140, "ADJ": 85},
        topics=[
            TopicItem(topic_id=0, keywords=["deep", "learning", "model"]),
            TopicItem(topic_id=1, keywords=["benchmark", "accuracy", "score"]),
        ],
        top_words=[
            WordFreqItem(word="learning", count=38),
            WordFreqItem(word="model", count=29),
        ],
        statistics=stats,
        sections={"Abstract": "This report summarizes..."},
        metadata=meta,
        processing_time_ms=110,
    )


def test_pdf_generation():
    """Test ReportLab PDF generation in ExportService."""
    analysis = create_sample_analysis()
    pdf_buffer = export_service.generate_pdf(analysis)

    assert isinstance(pdf_buffer, io.BytesIO)
    pdf_bytes = pdf_buffer.getvalue()
    assert len(pdf_bytes) > 0
    assert pdf_bytes.startswith(b"%PDF")


def test_csv_generation():
    """Test CSV generation in ExportService."""
    analysis = create_sample_analysis()
    csv_stream = export_service.generate_csv(analysis)

    assert isinstance(csv_stream, io.StringIO)
    csv_str = csv_stream.getvalue()
    assert len(csv_str) > 0
    assert "=== PAPER METADATA ===" in csv_str
    assert "deep learning" in csv_str
    assert "Geoffrey Hinton" in csv_str


def test_docx_generation():
    """Test python-docx generation in ExportService."""
    analysis = create_sample_analysis()
    docx_buffer = export_service.generate_docx(analysis)

    assert isinstance(docx_buffer, io.BytesIO)
    docx_bytes = docx_buffer.getvalue()
    assert len(docx_bytes) > 0
    assert docx_bytes.startswith(b"PK")


def test_get_export_pdf_api_success():
    """Test GET /api/export/{paper_id}?format=pdf endpoint."""
    analysis = create_sample_analysis("export-api-pdf-1")
    analysis_store[analysis.paper_id] = analysis

    response = client.get(f"/api/export/{analysis.paper_id}?format=pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "attachment;" in response.headers["content-disposition"]
    assert len(response.content) > 0


def test_get_export_csv_api_success():
    """Test GET /api/export/{paper_id}?format=csv endpoint."""
    analysis = create_sample_analysis("export-api-csv-1")
    analysis_store[analysis.paper_id] = analysis

    response = client.get(f"/api/export/{analysis.paper_id}?format=csv")
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert len(response.content) > 0
    assert b"=== PAPER METADATA ===" in response.content


def test_get_export_docx_api_success():
    """Test GET /api/export/{paper_id}?format=docx endpoint."""
    analysis = create_sample_analysis("export-api-docx-1")
    analysis_store[analysis.paper_id] = analysis

    response = client.get(f"/api/export/{analysis.paper_id}?format=docx")
    assert response.status_code == 200
    assert "wordprocessingml" in response.headers["content-type"]
    assert len(response.content) > 0


def test_get_export_api_not_found():
    """Test GET /api/export/{paper_id} returning 404 for missing paper."""
    response = client.get("/api/export/nonexistent-paper-id?format=pdf")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
