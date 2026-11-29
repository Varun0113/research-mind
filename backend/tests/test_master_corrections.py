"""Test Master Corrections — Diagram Validation, Research Summarization, and Export Resilience.

Validates:
1. Figure Validation: False text crops are rejected; genuine visual figures/drawings are accepted.
2. Research-Relevant Summarizer: Acknowledgements and generic AI filler are 100% excluded/penalized;
   methodology and empirical metrics are prioritized.
3. Export Resilience: PDF generation succeeds with XML characters (&, <, >), missing diagrams,
   and comparison models without raising HTTP 500.
"""

import io
from pathlib import Path
import fitz
import pytest

from app.models.analysis import (
    AnalysisMetadata,
    AnalysisResult,
    KeywordItem,
    StatisticsResult,
    TopicItem,
    WordFreqItem,
)
from app.models.comparison import (
    ComparisonResult,
    KeywordComparison,
    SimilarityScores,
    StatisticsComparison,
    SummaryComparison,
)
from app.models.diagram import ExtractedDiagram
from app.models.paper import DocumentProcessingStats, PaperMeta
from app.nlp.diagram_extractor import PDFDiagramExtractor
from app.nlp.summarizer import ExtractiveSummarizer
from app.services.export_service import export_service


def _sample_stats():
    return StatisticsResult(
        word_count=1500,
        unique_words=600,
        sentence_count=60,
        token_count=1700,
        paragraph_count=8,
        avg_sentence_length=25.0,
        reading_time_minutes=7.5,
        lexical_diversity=0.40,
    )


def _sample_meta(paper_id: str, title: str):
    return AnalysisMetadata(
        paper_id=paper_id,
        title=title,
        page_count=5,
        processing_time_ms=250,
        upload_timestamp="2026-08-16T12:00:00Z",
    )


@pytest.fixture
def summarizer():
    return ExtractiveSummarizer()


@pytest.fixture
def diagram_extractor(tmp_path):
    return PDFDiagramExtractor(output_dir=tmp_path / "diagrams")


# ─── 1. Figure Validation Tests ───────────────────────────────────────────────

def test_figure_validator_rejects_text_crop(diagram_extractor, tmp_path):
    """Test that a page with continuous text containing 'pipeline' is rejected as a false diagram."""
    pdf_path = tmp_path / "text_only_doc.pdf"
    doc = fitz.open()
    page = doc.new_page()
    # Insert normal paragraph text containing 'pipeline' and 'AlphaFold'
    page.insert_text(
        (50, 100),
        "Pipeline Overview: molecular data, AI systems can predict AlphaFold drug discovery.",
        fontsize=11,
    )
    for i in range(10):
        page.insert_text(
            (50, 130 + i * 20),
            f"This is continuous paragraph body text sentence {i+1} discussing computational biology.",
            fontsize=10,
        )
    doc.save(str(pdf_path))
    doc.close()

    diagrams = diagram_extractor.extract_diagrams(pdf_path, paper_id="test-paper-1")
    # Must NOT produce false diagram from plain text paragraph
    assert len(diagrams) == 0, "Plain paragraph text must not be extracted as a visual diagram"


def test_figure_validator_accepts_genuine_drawing(diagram_extractor, tmp_path):
    """Test that genuine vector drawing clusters with explicit Figure caption are accepted."""
    pdf_path = tmp_path / "vector_fig_doc.pdf"
    doc = fitz.open()
    page = doc.new_page()
    # Draw vector diagram boxes and lines
    for i in range(6):
        page.draw_rect(fitz.Rect(100 + i * 40, 150, 130 + i * 40, 200), color=(0.1, 0.2, 0.8), fill=(0.9, 0.9, 1.0))
        page.draw_line(fitz.Point(130 + i * 40, 175), fitz.Point(140 + i * 40, 175), color=(0.1, 0.2, 0.8))
    # Explicit figure caption
    page.insert_text((100, 230), "Figure 1: Proposed System Architecture and Processing Workflow", fontsize=10)
    doc.save(str(pdf_path))
    doc.close()

    diagrams = diagram_extractor.extract_diagrams(pdf_path, paper_id="test-paper-2")
    assert len(diagrams) >= 1
    assert diagrams[0].visual_validation_status in ("VALID_DIAGRAM", "VALID_FIGURE")
    assert "Figure 1" in diagrams[0].caption
    assert Path(diagrams[0].image_path).exists()
    assert Path(diagrams[0].image_path).stat().st_size > 3000


# ─── 2. Research-Relevant Summarizer Tests ────────────────────────────────────

def test_summarizer_excludes_acknowledgements(summarizer):
    """Test that acknowledgement and grant sentences are strictly excluded from summary."""
    sentences = [
        "We propose a novel transformer-based neural network architecture for NLP.",
        "Experimental results demonstrate an accuracy of 95.4% and an F1-score of 0.942.",
        "The authors will remain ever grateful to Dr. H. S. Ginwal for invaluable support.",
        "Financial support was provided by National Research Grant No 12345.",
        "In conclusion, our framework achieves state-of-the-art results on benchmark datasets.",
    ]
    summary_res = summarizer.summarize_with_metadata(sentences, summary_length=3)
    summary_text = summary_res.summary_text

    assert "Ginwal" not in summary_text
    assert "grateful" not in summary_text
    assert "Grant" not in summary_text
    assert "accuracy of 95.4%" in summary_text
    assert "novel transformer-based" in summary_text


def test_summarizer_penalizes_generic_ai_filler(summarizer):
    """Test that generic motivational filler sentences are penalized and concrete evidence is chosen."""
    sentences = [
        "As AI technologies continue to mature, artificial intelligence has attracted significant attention.",
        "The success of AI in fields like materials discovery shows enormous potential.",
        "We introduce an efficient attention mechanism that reduces computational latency by 35%.",
        "Our model achieves a BLEU score of 42.8 on the WMT-14 benchmark dataset.",
        "In conclusion, the proposed methodology substantially improves translation accuracy.",
    ]
    summary_res = summarizer.summarize_with_metadata(sentences, summary_length=3)
    selected_texts = [s.text for s in summary_res.selected_sentences]

    assert not any("continue to mature" in t for t in selected_texts)
    assert not any("materials discovery" in t for t in selected_texts)
    assert any("reduces computational latency by 35%" in t for t in selected_texts)
    assert any("BLEU score of 42.8" in t for t in selected_texts)


def test_summarizer_multi_page_diversity(summarizer):
    """Test that summary sentences do not cluster on a single page in multi-page documents."""
    sentences = [f"Empirical finding sentence {i+1} on topic evaluation." for i in range(30)]
    pages_data = []
    for p in range(1, 11):
        pages_data.append({"page_number": p, "clean_text": " ".join(sentences[(p-1)*3 : p*3])})

    summary_res = summarizer.summarize_with_metadata(
        sentences, summary_length=6, page_count=10, pages_data=pages_data
    )

    page_counts = {}
    for s in summary_res.selected_sentences:
        page_counts[s.source_page] = page_counts.get(s.source_page, 0) + 1

    for page_num, count in page_counts.items():
        assert count <= 2, f"Page {page_num} contributed {count} sentences (max 2 allowed)"


# ─── 3. Export PDF / DOCX Resilience Tests ────────────────────────────────────

def test_export_pdf_succeeds_with_xml_special_chars():
    """Test that PDF generation succeeds when title, summary, or keywords contain &, <, >."""
    analysis = AnalysisResult(
        paper_id="xml-paper-1",
        title="Deep Learning & AI in Healthcare: Models <v2.0> & Systems",
        summary="This study evaluates Transformer & CNN models where accuracy > 90% & error rate < 5%.",
        keywords=[KeywordItem(keyword="NLP & AI", score=0.08)],
        entities={"TECHNOLOGY": ["R&D System", "AT&T"]},
        topics=[TopicItem(topic_id=0, weight=0.6, keywords=["AI & ML", "health <data>"])],
        pos_distribution={"NOUN": 100, "VERB": 50},
        statistics=_sample_stats(),
        top_words=[WordFreqItem(word="ai", count=10)],
        sections={"Introduction & Background": "Some text content."},
        page_count=5,
        word_count=1500,
        sentence_count=60,
        token_count=1700,
        processing_time_ms=250,
        metadata=_sample_meta("xml-paper-1", "Deep Learning & AI in Healthcare: Models <v2.0> & Systems"),
    )

    pdf_buffer = export_service.generate_pdf(analysis)
    assert isinstance(pdf_buffer, io.BytesIO)
    pdf_bytes = pdf_buffer.getvalue()
    assert len(pdf_bytes) > 1000
    assert pdf_bytes.startswith(b"%PDF-"), "Generated file must be a valid PDF"


def test_export_pdf_succeeds_with_missing_diagram_file(tmp_path):
    """Test that PDF generation does not fail if a diagram image file is missing on disk."""
    fake_path = tmp_path / "non_existent_diagram.png"
    analysis = AnalysisResult(
        paper_id="missing-diag-paper",
        title="Research Paper with Missing Diagram",
        summary="Summary of research paper.",
        keywords=[KeywordItem(keyword="transformer", score=0.08)],
        entities={},
        topics=[],
        pos_distribution={},
        statistics=_sample_stats(),
        top_words=[],
        sections={},
        page_count=2,
        word_count=500,
        sentence_count=20,
        token_count=600,
        processing_time_ms=100,
        metadata=_sample_meta("missing-diag-paper", "Research Paper with Missing Diagram"),
        diagrams=[
            ExtractedDiagram(
                diagram_id="missing_diag_1",
                paper_id="missing-diag-paper",
                page_number=2,
                caption="Figure 1: Missing diagram file",
                diagram_type="Architecture",
                confidence=0.85,
                image_url="/api/diagrams/missing_diag_1.png",
                image_path=str(fake_path),
                width=800,
                height=600,
            )
        ],
    )

    pdf_buffer = export_service.generate_pdf(analysis)
    assert isinstance(pdf_buffer, io.BytesIO)
    assert len(pdf_buffer.getvalue()) > 1000


def test_export_with_comparison_models():
    """Test that PDF, DOCX, and CSV generation handle ComparisonResult Pydantic models."""
    analysis = AnalysisResult(
        paper_id="comp-export-1",
        title="Primary Paper Title",
        summary="Summary of paper 1.",
        keywords=[KeywordItem(keyword="nlp", score=0.08)],
        entities={"ORG": ["DeepMind"]},
        topics=[TopicItem(topic_id=0, weight=0.5, keywords=["nlp", "ai"])],
        pos_distribution={"NOUN": 50},
        statistics=_sample_stats(),
        top_words=[],
        sections={},
        page_count=4,
        word_count=1200,
        sentence_count=50,
        token_count=1400,
        processing_time_ms=200,
        metadata=_sample_meta("comp-export-1", "Primary Paper Title"),
    )

    comp = ComparisonResult(
        paper_1_id="comp-export-1",
        paper_2_id="comp-export-2",
        paper_1_title="Primary Paper Title",
        paper_2_title="Comparison Paper Title",
        similarity_scores=SimilarityScores(
            jaccard=0.75, cosine=0.88, semantic=0.82, is_semantic_used=True, overall=0.85
        ),
        keyword_comparison=KeywordComparison(
            shared_keywords=["nlp", "models"],
            unique_to_paper_1=["transformers"],
            unique_to_paper_2=["cnn"],
            overlap_percentage=60.0,
        ),
        entity_overlap=[],
        topic_alignment=[],
        pos_comparison=[],
        statistics_comparison=StatisticsComparison(
            paper_1_word_count=1200,
            paper_2_word_count=1400,
            paper_1_sentence_count=50,
            paper_2_sentence_count=60,
            word_count_diff=200,
            sentence_count_diff=10,
        ),
        section_comparison=[],
        summary_comparison=SummaryComparison(
            paper_1_summary="Summary of paper 1.",
            paper_2_summary="Summary of paper 2.",
        ),
        overall_score=0.85,
    )

    # PDF
    pdf_buf = export_service.generate_pdf(analysis, comparison=comp)
    assert len(pdf_buf.getvalue()) > 1000

    # DOCX
    docx_buf = export_service.generate_docx(analysis, comparison=comp)
    assert len(docx_buf.getvalue()) > 1000

    # CSV
    csv_stream = export_service.generate_csv(analysis, comparison=comp)
    assert len(csv_stream.getvalue()) > 100

    # JSON
    json_buf = export_service.generate_json(analysis, comparison=comp)
    assert len(json_buf.getvalue()) > 100


# ─── 4. Sentence Tokenizer & Extractive Summary Correction Tests ──────────────

def test_tokenizer_preserves_decimals_abbreviations():
    """Test that tokenizer does not split on decimal numbers, percentages, or scientific abbreviations."""
    from app.nlp.tokenizer import NLPTokenizer

    tok = NLPTokenizer()
    text = (
        "Experimental results demonstrate an accuracy of 96.2% on benchmark datasets. "
        "As shown in Fig. 2, the proposed model outperforms baseline by 14.5% (Smith et al., 2020). "
        "The learning rate was initialized to 0.001 with weight decay of 1e-4."
    )
    sents = tok.tokenize_sentences(text)
    assert len(sents) == 3
    assert "accuracy of 96.2% on benchmark datasets." in sents[0]
    assert "Fig. 2" in sents[1]
    assert "Smith et al., 2020" in sents[1]
    assert "0.001" in sents[2]


def test_cleaner_strips_heading_prefix_and_isolates_sentence():
    """Test that cleaner strips 'Abstract:' and heading markers from the beginning of body sentences."""
    from app.nlp.cleaner import TextCleaner

    cleaner = TextCleaner()
    s1, sec1 = cleaner.strip_heading_prefix("Abstract: We propose a novel neural architecture for NLP processing.")
    assert s1 == "We propose a novel neural architecture for NLP processing."
    assert sec1 == "Abstract"

    s2, sec2 = cleaner.strip_heading_prefix("1. Introduction — Deep learning models have achieved great success.")
    assert s2 == "Deep learning models have achieved great success."
    assert sec2 == "Introduction"


def test_summarizer_title_abstract_separation_and_provenance(summarizer):
    """Test that Title and Abstract are cleanly separated, and sentence inherits correct Section and Page."""
    pages_data = [
        {
            "page_number": 1,
            "raw_text": (
                "Deep Learning & Natural Language Processing: Systems <v2.0>\n"
                "John Doe, Jane Smith\n"
                "Abstract: We propose a novel neural architecture for NLP processing.\n"
                "The primary objective is to optimize inference latency on embedded devices.\n"
            ),
        },
        {
            "page_number": 2,
            "raw_text": (
                "Methodology\n"
                "Our framework consists of a multi-head sparse attention mechanism.\n"
                "We train the network using AdamW optimizer with cosine learning rate schedule.\n"
            ),
        },
        {
            "page_number": 3,
            "raw_text": (
                "Results\n"
                "Experimental results demonstrate an accuracy of 96.2% on benchmark datasets.\n"
                "Our model outperforms baseline by 14.5% in classification precision.\n"
                "Conclusion\n"
                "In conclusion, our framework achieves state-of-the-art results with 35% reduced latency.\n"
            ),
        },
    ]

    title = "Deep Learning & Natural Language Processing: Systems <v2.0>"
    summary_res = summarizer.summarize_with_metadata(
        sentences=[],
        mode="auto",
        page_count=3,
        pages_data=pages_data,
        paper_title=title,
    )

    # 1. Verify summary sentence count is healthy (not artificially limited to 2!)
    assert summary_res.sentence_count >= 4

    # 2. Verify title is NOT in the extracted sentences
    for sent in summary_res.selected_sentences:
        assert sent.text != title
        assert not sent.text.startswith("Deep Learning & Natural Language Processing: Systems <v2.0>")
        assert not sent.text.startswith("Abstract:")

    # 3. Verify exact sentence texts are complete and not truncated
    texts = [s.text for s in summary_res.selected_sentences]
    assert any("96.2%" in t or "14.5%" in t for t in texts)
    assert any("We propose a novel neural architecture for NLP processing." in t for t in texts)
    assert any("In conclusion, our framework achieves state-of-the-art results" in t for t in texts)

    # 4. Verify sections and pages are accurate
    section_map = {s.text: s.source_section for s in summary_res.selected_sentences}
    page_map = {s.text: s.source_page for s in summary_res.selected_sentences}

    for text, sec in section_map.items():
        if "We propose a novel" in text:
            assert sec == "Abstract"
            assert page_map[text] == 1
        elif "Experimental results" in text or "outperforms baseline" in text:
            assert sec == "Results"
            assert page_map[text] == 3
        elif "In conclusion" in text:
            assert sec == "Conclusion"
            assert page_map[text] == 3


def test_extractive_verbatim_integrity(summarizer):
    """Test that 100% of extracted summary sentences exist verbatim in the source text."""
    source_sentences = [
        "Natural language processing has made significant progress in recent years.",
        "We address the problem of efficient sequence modeling on resource-constrained hardware.",
        "Our method introduces dynamic token pruning to eliminate redundant computation.",
        "Experimental results demonstrate an accuracy of 94.8% on benchmark datasets.",
        "The model achieves a 3.2x speedup over standard Transformer implementations.",
        "In conclusion, our approach provides an effective solution for edge device deployment.",
    ]

    summary_res = summarizer.summarize_with_metadata(source_sentences, summary_length=4)
    assert summary_res.sentence_count >= 3

    for ranked_sent in summary_res.selected_sentences:
        # Must exist verbatim in source_sentences
        assert ranked_sent.text in source_sentences, f"Sentence '{ranked_sent.text}' not in source!"

