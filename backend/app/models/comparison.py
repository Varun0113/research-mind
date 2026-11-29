"""Pydantic schemas for Phase 4 — Comparison Workspace."""

from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class ComparisonRequest(BaseModel):
    """Request model for POST /api/compare."""

    paper_id_1: str = Field(
        ...,
        description="UUID of first paper to compare",
    )
    paper_id_2: str = Field(
        ...,
        description="UUID of second paper to compare",
    )

    @model_validator(mode="before")
    @classmethod
    def populate_aliases(cls, values: dict) -> dict:
        """Support paper_id_a / paper_id_b as aliases."""
        if isinstance(values, dict):
            if "paper_id_a" in values and "paper_id_1" not in values:
                values["paper_id_1"] = values["paper_id_a"]
            if "paper_id_b" in values and "paper_id_2" not in values:
                values["paper_id_2"] = values["paper_id_b"]
        return values


class SimilarityScores(BaseModel):
    """Container for calculated similarity scores across multiple aspects."""

    jaccard: float = Field(
        ...,
        description="Keyword Jaccard similarity",
    )
    cosine: float = Field(
        ...,
        description="TF-IDF Cosine similarity",
    )
    semantic: Optional[float] = Field(
        None,
        description="Semantic similarity score",
    )
    is_semantic_used: bool = Field(
        False,
        description="Whether SentenceTransformers model was used",
    )
    overall: float = Field(
        ...,
        description="Overall similarity score",
    )
    keyword_similarity: float = Field(
        0.0,
        description="Keyword similarity score",
    )
    topic_similarity: float = Field(
        0.0,
        description="LDA Topic alignment score",
    )
    entity_similarity: float = Field(
        0.0,
        description="Entity overlap Jaccard score",
    )
    pos_similarity: float = Field(
        0.0,
        description="POS tag distribution cosine similarity",
    )
    vocabulary_overlap: float = Field(
        0.0,
        description="Full vocabulary Jaccard overlap",
    )
    abstract_similarity: Optional[float] = Field(
        None,
        description="Abstract section similarity if available",
    )


class KeywordComparison(BaseModel):
    """Keyword difference and overlap details."""

    shared_keywords: List[str]
    unique_to_paper_1: List[str]
    unique_to_paper_2: List[str]
    overlap_percentage: float = Field(
        ...,
        description="Percentage of total unique keywords shared",
    )


class EntityOverlapItem(BaseModel):
    """Side-by-side NER entity overlap per label."""

    label: str
    shared_entities: List[str]
    paper_1_count: int
    paper_2_count: int
    overlap_percentage: float


class TopicAlignmentItem(BaseModel):
    """Topic alignment between Paper 1 and Paper 2 topics."""

    topic_1_id: int
    topic_1_keywords: List[str]
    topic_2_id: int
    topic_2_keywords: List[str]
    alignment_score: float


class POSComparisonItem(BaseModel):
    """POS tag distribution comparison per tag."""

    pos_tag: str
    paper_1_count: int
    paper_2_count: int
    diff: int


class StatisticsComparison(BaseModel):
    """Comparative document text statistics."""

    paper_1_word_count: int
    paper_2_word_count: int
    paper_1_sentence_count: int
    paper_2_sentence_count: int
    word_count_diff: int
    sentence_count_diff: int


class SectionComparisonItem(BaseModel):
    """Document section presence comparison."""

    section_name: str
    present_in_paper_1: bool
    present_in_paper_2: bool


class SummaryComparison(BaseModel):
    """Side-by-side extractive summaries."""

    paper_1_summary: str
    paper_2_summary: str


class ComparisonResult(BaseModel):
    """Structured comparison result model for POST /api/compare."""

    paper_1_id: str
    paper_2_id: str
    paper_1_title: str
    paper_2_title: str
    similarity_scores: SimilarityScores
    keyword_comparison: KeywordComparison
    entity_overlap: List[EntityOverlapItem]
    topic_alignment: List[TopicAlignmentItem]
    pos_comparison: List[POSComparisonItem]
    statistics_comparison: StatisticsComparison
    section_comparison: List[SectionComparisonItem]
    summary_comparison: SummaryComparison
    overall_score: float
    shared_organizations: List[str] = Field(default_factory=list)
    shared_authors: List[str] = Field(default_factory=list)
    shared_locations: List[str] = Field(default_factory=list)
    shared_technical_terms: List[str] = Field(default_factory=list)
    shared_topics: List[str] = Field(default_factory=list)
    unique_entities_paper_1: List[str] = Field(default_factory=list)
    unique_entities_paper_2: List[str] = Field(default_factory=list)

