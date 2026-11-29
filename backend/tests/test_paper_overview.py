"""Tests for Paper Overview & Research Motive Extractor.

Verifies:
- 100% extractive sourcing (every extracted sentence is verbatim from input).
- Extraction of Motive ('Why this paper?'), Objective, Contributions, Findings, and Conclusion.
- Exact provenance tracking (section, page).
- Zero hallucination and complete sentences.
"""

import pytest

from app.nlp.paper_overview import PaperOverviewExtractor


@pytest.fixture
def extractor():
    return PaperOverviewExtractor()


@pytest.fixture
def mock_paper_pages():
    return [
        {
            "page_number": 1,
            "raw_text": (
                "Deep Learning in Scientific Discovery\n"
                "Abstract\n"
                "Traditional computational methods suffer from significant scalability limitations when analyzing large astronomical surveys.\n"
                "In this paper, we propose a novel deep learning framework to autonomously detect gravitational lenses.\n"
            ),
        },
        {
            "page_number": 2,
            "raw_text": (
                "Introduction\n"
                "The primary objective of this work is to establish an end-to-end pipeline capable of processing terabyte-scale sky surveys in real time.\n"
                "Our key contributions include a novel attention mechanism and a curated benchmark dataset.\n"
            ),
        },
        {
            "page_number": 3,
            "raw_text": (
                "Results\n"
                "Experimental results demonstrate an accuracy of 96.2% on the benchmark dataset, outperforming baseline models by 14.5%.\n"
                "Conclusion\n"
                "In conclusion, our framework demonstrates that automated deep learning significantly accelerates astronomical discoveries.\n"
            ),
        },
    ]


def test_extract_overview_all_fields(extractor, mock_paper_pages):
    """Test overview extracts all core research fields with provenance."""
    overview = extractor.extract_overview(
        pages_data=mock_paper_pages,
        paper_title="Deep Learning in Scientific Discovery",
        keywords=["astronomy", "gravitational lenses", "deep learning"],
    )

    # 1. Main Topic & Domain
    topic_info = overview["main_topic"]
    assert "Deep Learning" in topic_info["primary_topic"]
    assert "astronomy" in topic_info["secondary_topics"] or "gravitational lenses" in topic_info["secondary_topics"]
    assert topic_info["research_domain"] == "Physical & Astronomical Sciences"

    # 2. Why This Paper? (Motive / Problem)
    motive = overview["why_this_paper"]
    assert len(motive) >= 1
    assert "suffer from significant scalability limitations" in motive[0]["text"]
    assert motive[0]["source_page"] == 1

    # 3. Main Objective
    objective = overview["main_objective"]
    assert len(objective) >= 1
    assert any("primary objective" in o["text"] or "we propose" in o["text"] for o in objective)

    # 4. Key Contributions
    contributions = overview["key_contributions"]
    assert len(contributions) >= 1
    assert any("contributions include" in c["text"] or "novel" in c["text"] for c in contributions)

    # 5. Main Findings
    findings = overview["main_findings"]
    assert len(findings) >= 1
    assert any("96.2%" in f["text"] for f in findings)
    assert findings[0]["source_page"] == 3

    # 6. Conclusion
    concl = overview["conclusion"]
    assert len(concl) >= 1
    assert any("In conclusion" in c["text"] for c in concl)
    assert concl[0]["source_page"] == 3


def test_overview_is_strictly_extractive(extractor, mock_paper_pages):
    """Verify all extracted overview sentences are 100% verbatim from source pages."""
    overview = extractor.extract_overview(
        pages_data=mock_paper_pages,
        paper_title="Deep Learning in Scientific Discovery",
        keywords=["deep learning"],
    )

    all_raw = " ".join(p["raw_text"] for p in mock_paper_pages)

    categories = ["why_this_paper", "main_objective", "key_contributions", "main_findings", "conclusion"]
    for cat in categories:
        for item in overview[cat]:
            assert item["text"] in all_raw, f"Extracted sentence '{item['text']}' is not verbatim in source PDF!"
