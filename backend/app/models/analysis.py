"""Pydantic schemas for Phase 3 — Analytics Workspace & Complete NLP Pipeline.

Phase 6 & Master Intelligence additions:
- DocumentProcessingStats: Full-paper 667-page processing coverage metrics.
- EntityItem: Rich normalized & validated named entity with page tracking.
- ExtractedSummary: Rich sentence-level metadata, coverage metrics, and modes.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from app.models.paper import DocumentProcessingStats


class KeywordItem(BaseModel):
    """TF-IDF extracted keyword and its weight score."""

    keyword: str
    score: float = Field(..., description="TF-IDF weight score of the keyword")


class TopicItem(BaseModel):
    """LDA Topic model result item."""

    topic_id: int
    keywords: List[str]
    weight: float = Field(
        default=1.0, description="Relative topic weight or importance"
    )


class WordFreqItem(BaseModel):
    """Word frequency count item."""

    word: str
    count: int


class StatisticsResult(BaseModel):
    """Calculated text statistics metrics."""

    word_count: int
    unique_words: int
    sentence_count: int
    token_count: int
    paragraph_count: int
    avg_sentence_length: float
    reading_time_minutes: float
    lexical_diversity: float


class AnalysisMetadata(BaseModel):
    """Metadata regarding paper analysis processing."""

    paper_id: str
    title: str
    page_count: int
    processing_time_ms: int
    upload_timestamp: str


class EntityItem(BaseModel):
    """Validated and normalized named entity with page-level provenance."""

    name: str = Field(..., description="Normalized entity name string")
    label: str = Field(..., description="Entity category: PERSON, ORG, GPE, PRODUCT, etc.")
    count: int = Field(default=1, description="Frequency count in document")
    confidence: float = Field(default=0.90, description="Validation confidence score")
    pages: List[int] = Field(default_factory=list, description="Source PDF page numbers")
    sections: List[str] = Field(default_factory=list, description="Source section names")


# ---------------------------------------------------------------------------
# Phase 6 & Master Intelligence: Extractive Summary Metadata
# ---------------------------------------------------------------------------


class OverviewSourceItem(BaseModel):
    """Source-backed evidence sentence for Paper Overview."""

    text: str = Field(..., description="Verbatim source sentence")
    source_section: str = Field(..., description="Section provenance name")
    source_page: int = Field(..., description="1-based source PDF page")
    category: str = Field(..., description="Overview role category")


class PrimaryTopicInfo(BaseModel):
    """Extractive primary and secondary topic classification."""

    primary_topic: str = Field(..., description="Primary research subject derived from paper")
    secondary_topics: List[str] = Field(default_factory=list, description="Secondary focus areas")
    research_domain: str = Field(..., description="Broad academic discipline / research domain")


class PaperOverview(BaseModel):
    """Extractive Paper Overview answering high-level research questions from source evidence."""

    main_topic: PrimaryTopicInfo
    why_this_paper: List[OverviewSourceItem] = Field(
        default_factory=list, description="Source sentences describing problem, gap, or motive"
    )
    main_objective: List[OverviewSourceItem] = Field(
        default_factory=list, description="Source sentences describing primary objective"
    )
    key_contributions: List[OverviewSourceItem] = Field(
        default_factory=list, description="Source sentences describing key contributions"
    )
    main_findings: List[OverviewSourceItem] = Field(
        default_factory=list, description="Source sentences describing empirical findings"
    )
    conclusion: List[OverviewSourceItem] = Field(
        default_factory=list, description="Source sentences describing conclusion and takeaways"
    )


class RankedSentence(BaseModel):
    """A single sentence selected for the extractive summary, with ranking metadata.

    Attributes:
        sentence_index: Original position of sentence in the document (0-based).
        sentence_rank: Rank by TF-IDF score (1 = highest relevance).
        summary_score: Aggregated TF-IDF weight of the sentence.
        text: The sentence text as it appears in the original document.
        source_page: Exact page number (1-based).
        source_section: Section category name.
        extraction_reason: Traceability extraction reason.
        category: Research role category.
        sentence_integrity_score: Sentence completeness and integrity confidence score.
        status_flag: Operational flag e.g. SUMMARY_OVER_FILTERED.
    """

    sentence_index: int = Field(..., description="Original sentence position (0-based)")
    sentence_rank: int = Field(..., description="Rank by TF-IDF score (1 = best)")
    summary_score: float = Field(..., description="Aggregated TF-IDF sentence weight")
    text: str = Field(..., description="Original sentence text")
    source_page: int = Field(default=1, description="Exact source page number (1-based)")
    source_section: str = Field(default="General", description="Section category name")
    extraction_reason: str = Field(
        default="TF-IDF Relevance", description="Traceability extraction reason"
    )
    category: Optional[str] = Field(default="General", description="Research role category")
    sentence_integrity_score: Optional[float] = Field(
        default=1.0, description="Sentence integrity validation score (0.0 to 1.0)"
    )
    status_flag: Optional[str] = Field(
        default=None, description="Status flag e.g. SUMMARY_OVER_FILTERED"
    )


class ExtractedSummary(BaseModel):
    """Rich extractive summary with sentence-level metadata and diversity coverage.

    Attributes:
        summary_text: Full joined summary text (sentences in document order).
        selected_sentences: Individual ranked sentences with metadata.
        sentence_count: Number of sentences in the summary.
        processing_time_ms: Time taken by summarizer in milliseconds.
        algorithm: Algorithm used ('tfidf-diversity' or 'tfidf-section-aware').
        summary_mode: Summary mode ('short', 'detailed', 'comprehensive', 'auto').
        sections_covered: List of distinct document sections represented in summary.
        page_ranges_covered: List of page intervals covered (e.g., ['Pages 1-12', 'Pages 30-45']).
    """

    summary_text: str = Field(..., description="Full joined summary text")
    selected_sentences: List[RankedSentence] = Field(
        default_factory=list, description="Selected sentences with rank metadata"
    )
    sentence_count: int = Field(default=5, description="Number of summary sentences")
    processing_time_ms: int = Field(
        default=0, description="Summarizer processing time in ms"
    )
    algorithm: str = Field(default="tfidf-diversity", description="Summarization algorithm used")
    summary_mode: str = Field(default="auto", description="Summary depth mode")
    sections_covered: List[str] = Field(
        default_factory=list, description="Document sections represented"
    )
    page_ranges_covered: List[str] = Field(
        default_factory=list, description="Page range strings represented"
    )


# ---------------------------------------------------------------------------
# Core AnalysisResult
# ---------------------------------------------------------------------------


class AnalysisResult(BaseModel):
    """Complete NLP Pipeline Analysis Result object."""

    paper_id: str
    title: str
    page_count: int
    word_count: int
    sentence_count: int
    token_count: int
    summary: str
    keywords: List[KeywordItem]
    entities: Dict[str, List[str]]
    pos_distribution: Dict[str, int]
    topics: List[TopicItem]
    top_words: List[WordFreqItem]
    statistics: StatisticsResult
    sections: Dict[str, str]
    metadata: AnalysisMetadata
    processing_time_ms: int
    # Master intelligence fields
    document_stats: Optional[DocumentProcessingStats] = Field(
        default=None,
        description="Full-paper processing coverage statistics",
    )
    rich_entities: Optional[List[EntityItem]] = Field(
        default_factory=list,
        description="Validated normalized entities with page provenance",
    )
    extracted_summary: Optional[ExtractedSummary] = Field(
        default=None,
        description="Rich extractive summary with sentence ranking & diversity metadata",
    )
    architecture_analysis: Optional[object] = Field(
        default=None,
        description="Architecture & methodology section analysis",
    )
    conclusion_analysis: Optional[object] = Field(
        default=None,
        description="Conclusion, future work, and key takeaways analysis",
    )
    diagrams: Optional[List[object]] = Field(
        default_factory=list,
        description="Extracted visual diagrams and figure artifacts",
    )
    document_structure: Optional[List[object]] = Field(
        default_factory=list,
        description="Hierarchical document section tree nodes",
    )
    findings: Optional[List[object]] = Field(
        default_factory=list,
        description="Top extracted key research findings",
    )
    results_and_metrics: Optional[List[object]] = Field(
        default_factory=list,
        description="Quantitative experimental metrics",
    )
    summary_config: Optional[Dict[str, object]] = Field(
        default_factory=dict,
        description="Extractive summary configuration parameters",
    )
    paper_overview: Optional[PaperOverview] = Field(
        default=None,
        description="Structured extractive Paper Overview with source-backed evidence",
    )
