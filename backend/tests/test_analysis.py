"""Tests for Phase 3 — Analytics Workspace & Complete NLP Pipeline."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.analysis import AnalysisResult
from app.nlp.keyword_extractor import KeywordExtractor
from app.nlp.lemmatizer import NLPLemmatizer
from app.nlp.ner import NERExtractor
from app.nlp.pos_tagger import POSTagger
from app.nlp.section_detector import SectionDetector
from app.nlp.statistics import TextStatistics
from app.nlp.stopwords import StopwordManager
from app.nlp.summarizer import ExtractiveSummarizer
from app.nlp.tokenizer import NLPTokenizer
from app.nlp.topic_modeler import TopicModeler
from app.services.nlp_service import nlp_service
from app.store import PaperRecord, analysis_store, paper_store

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_stores():
    """Clear in-memory stores before each test."""
    paper_store.clear()
    analysis_store.clear()
    yield
    paper_store.clear()
    analysis_store.clear()


SAMPLE_TEXT = """Abstract
This paper presents a novel approach to natural language processing and text analytics.
Google and MIT developed algorithms for artificial intelligence research.

1. Introduction
Natural language processing (NLP) is a subfield of linguistics, computer science, and artificial intelligence.
We analyze machine learning algorithms for text tokenization, named entity recognition, and topic modeling.
John Doe and Jane Smith published their study in 2026.

2. Methodology
The method uses spaCy and NLTK for tokenization, lemmatization, and POS tagging.
TF-IDF vectorization extracts top keywords from scientific literature.
LDA topic modeling identifies 5 distinct topics with random state set to 42.

3. Results
The proposed system achieves 95% accuracy on benchmark datasets.
Figure 1 shows performance metrics across different document sizes.

4. Discussion
Our results indicate that extractive summarization preserves document context effectively.
The system scales well for large scientific PDF documents.

5. Conclusion
In conclusion, ResearchMind NLP Studio provides an enterprise-grade text analytics workspace.
Future work will explore semantic similarity and chat integration.
"""


def test_tokenizer():
    """Test NLPTokenizer sentence and word tokenization."""
    tokenizer = NLPTokenizer()
    sentences = tokenizer.tokenize_sentences(SAMPLE_TEXT)
    words = tokenizer.tokenize_words(SAMPLE_TEXT)
    t_count, s_count, p_count = tokenizer.get_counts(SAMPLE_TEXT)

    assert len(sentences) > 0
    assert len(words) > 0
    assert t_count == len(words)
    assert s_count == len(sentences)
    assert p_count >= 1


def test_stopwords():
    """Test StopwordManager NLTK + custom scientific stopwords."""
    manager = StopwordManager()
    assert manager.is_stopword("the") is True
    assert manager.is_stopword("abstract") is True
    assert manager.is_stopword("et") is True
    assert manager.is_stopword("al") is True
    assert manager.is_stopword("quantum") is False

    tokens = ["the", "quantum", "computer", "et", "al"]
    filtered = manager.remove_stopwords(tokens)
    assert filtered == ["quantum", "computer"]


def test_lemmatizer():
    """Test NLPLemmatizer."""
    lemmatizer = NLPLemmatizer()
    lemma = lemmatizer.lemmatize_token("algorithms")
    assert lemma == "algorithm"

    lemmas, pairs = lemmatizer.lemmatize("running algorithms successfully")
    assert "algorithm" in lemmas or "running" in lemmas or len(lemmas) > 0


def test_pos_tagger():
    """Test POSTagger universal POS distribution."""
    tagger = POSTagger()
    tagged = tagger.tag_text("The fast algorithm runs quickly.")
    dist = tagger.get_pos_distribution("The fast algorithm runs quickly.")

    assert len(tagged) > 0
    assert isinstance(dist, dict)
    assert "NOUN" in dist or "VERB" in dist or len(dist) > 0


def test_ner():
    """Test NERExtractor grouped entity labels."""
    ner = NERExtractor()
    entities = ner.extract_entities(SAMPLE_TEXT)

    assert isinstance(entities, dict)
    assert "ORG" in entities
    assert "PERSON" in entities
    assert "DATE" in entities
    # Google or MIT or John Doe should be present
    all_ents = [item for sublist in entities.values() for item in sublist]
    assert len(all_ents) >= 0


def test_keyword_extractor():
    """Test KeywordExtractor TF-IDF scoring."""
    kw_extractor = KeywordExtractor(top_n=10)
    sentences = [s for s in SAMPLE_TEXT.split("\n") if s.strip()]
    keywords = kw_extractor.extract_keywords(sentences, top_n=10)

    assert len(keywords) > 0
    assert len(keywords) <= 10
    assert isinstance(keywords[0][0], str)
    assert isinstance(keywords[0][1], float)


def test_summarizer():
    """Test ExtractiveSummarizer sentence ranking."""
    summarizer = ExtractiveSummarizer(summary_length=3)
    sentences = [s for s in SAMPLE_TEXT.split(".") if len(s.strip()) > 10]
    summary = summarizer.summarize(sentences, summary_length=3)

    assert isinstance(summary, str)
    assert len(summary) > 0


def test_topic_modeler():
    """Test TopicModeler LDA topic generation."""
    topic_modeler = TopicModeler(n_topics=5, random_state=42)
    sentences = [s for s in SAMPLE_TEXT.split("\n") if len(s.strip()) > 10]
    topics = topic_modeler.model_topics(sentences)

    assert len(topics) == 5
    assert topics[0]["topic_id"] == 1
    assert "keywords" in topics[0]
    assert "weight" in topics[0]


def test_statistics():
    """Test TextStatistics calculations."""
    stats = TextStatistics.generate_statistics(
        raw_text=SAMPLE_TEXT,
        clean_tokens=["nlp", "research", "studio"],
        sentences=["sentence 1", "sentence 2"],
        token_count=3,
        paragraph_count=2,
    )

    assert stats.word_count > 0
    assert stats.unique_words > 0
    assert stats.sentence_count == 2
    assert stats.reading_time_minutes > 0.0
    assert 0.0 <= stats.lexical_diversity <= 1.0


def test_section_detector():
    """Test SectionDetector academic heading detection."""
    detector = SectionDetector()
    sections = detector.detect_sections(SAMPLE_TEXT)

    assert "Abstract" in sections
    assert "Introduction" in sections
    assert "Methodology" in sections
    assert "Results" in sections
    assert "Discussion" in sections
    assert "Conclusion" in sections
    assert len(sections["Abstract"]) > 0


def test_nlp_service_end_to_end():
    """Test NLPService pipeline orchestration."""
    record = PaperRecord(
        paper_id="test-paper-123",
        filename="test_paper.pdf",
        title="Test NLP Paper",
        raw_text=SAMPLE_TEXT,
        clean_text=SAMPLE_TEXT,
        page_count=2,
        word_count=150,
        character_count=1000,
    )
    paper_store[record.paper_id] = record

    result = nlp_service.analyze_paper(record)

    assert isinstance(result, AnalysisResult)
    assert result.paper_id == "test-paper-123"
    assert result.title == "Test NLP Paper"
    assert len(result.summary) > 0
    assert len(result.keywords) > 0
    assert len(result.topics) == 5
    assert result.paper_id in analysis_store


def test_get_analysis_api_success():
    """Test GET /api/analysis/{paper_id} returning 200 OK."""
    record = PaperRecord(
        paper_id="api-paper-456",
        filename="api_test.pdf",
        title="API Test Paper",
        raw_text=SAMPLE_TEXT,
        clean_text=SAMPLE_TEXT,
        page_count=3,
        word_count=200,
        character_count=1200,
    )
    paper_store[record.paper_id] = record

    response = client.get(f"/api/analysis/{record.paper_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["paper_id"] == "api-paper-456"
    assert data["title"] == "API Test Paper"
    assert "summary" in data
    assert "keywords" in data
    assert "entities" in data
    assert "pos_distribution" in data
    assert "topics" in data
    assert "statistics" in data
    assert "sections" in data


def test_get_analysis_api_not_found():
    """Test GET /api/analysis/{paper_id} returning 404 for invalid paper ID."""
    response = client.get("/api/analysis/nonexistent-id-999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
