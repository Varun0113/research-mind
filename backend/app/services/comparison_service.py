"""Comparison Service — Phase 4: Comparison Service Logic.

Orchestrates paper comparison between Paper A and Paper B:
- Keyword comparison (Jaccard, shared, unique, overlap %)
- TF-IDF Cosine & Semantic similarity (with automatic fallback)
- Named Entity overlap per label
- LDA Topic alignment
- POS tag distribution comparison
- Statistics & Sections comparison
- Summary side-by-side comparison

Rule C-02: Orchestration in app/services/, pure algorithms in app/nlp/.
"""

from typing import Dict, List

from app.models.analysis import AnalysisResult
from app.models.comparison import (
    ComparisonResult,
    EntityOverlapItem,
    KeywordComparison,
    POSComparisonItem,
    SectionComparisonItem,
    SimilarityScores,
    StatisticsComparison,
    SummaryComparison,
    TopicAlignmentItem,
)
from app.nlp.similarity import SimilarityEngine
from app.store import analysis_store, paper_store


class ComparisonService:
    """Service orchestrating multi-aspect NLP comparison."""

    def __init__(self):
        """Initialize ComparisonService."""
        self.similarity_engine = SimilarityEngine()

    def compare_papers(
        self,
        paper_id_1: str,
        paper_id_2: str,
    ) -> ComparisonResult:
        """Compare two research papers by paper_id.

        Args:
            paper_id_1: ID of first paper.
            paper_id_2: ID of second paper.

        Returns:
            ComparisonResult object populated with analytics.

        Raises:
            ValueError: If paper IDs are identical.
            KeyError: If either paper ID is missing from analysis_store.
        """
        if paper_id_1 == paper_id_2:
            raise ValueError("Cannot compare a paper with itself.")

        if paper_id_1 not in analysis_store:
            raise KeyError(
                f"Analysis result for paper '{paper_id_1}' not found.",
            )
        if paper_id_2 not in analysis_store:
            raise KeyError(
                f"Analysis result for paper '{paper_id_2}' not found.",
            )

        analysis_1: AnalysisResult = analysis_store[paper_id_1]
        analysis_2: AnalysisResult = analysis_store[paper_id_2]

        text_1 = ""
        text_2 = ""

        if paper_id_1 in paper_store:
            p1 = paper_store[paper_id_1]
            text_1 = p1.clean_text or p1.raw_text
        if paper_id_2 in paper_store:
            p2 = paper_store[paper_id_2]
            text_2 = p2.clean_text or p2.raw_text

        if not text_1:
            kw_str_1 = " ".join(kw.keyword for kw in analysis_1.keywords)
            text_1 = f"{analysis_1.summary} {kw_str_1}"
        if not text_2:
            kw_str_2 = " ".join(kw.keyword for kw in analysis_2.keywords)
            text_2 = f"{analysis_2.summary} {kw_str_2}"

        # 1. Similarity Scores Calculation
        kw_set_1 = {kw.keyword.lower() for kw in analysis_1.keywords}
        kw_set_2 = {kw.keyword.lower() for kw in analysis_2.keywords}

        jaccard_score = self.similarity_engine.jaccard_similarity(
            kw_set_1,
            kw_set_2,
        )
        cosine_score = self.similarity_engine.cosine_similarity_text(
            text_1,
            text_2,
        )
        sem_tuple = self.similarity_engine.semantic_similarity_text(
            text_1,
            text_2,
        )
        semantic_score, is_sem_used = sem_tuple

        pos_sim = self.similarity_engine.pos_similarity(
            analysis_1.pos_distribution,
            analysis_2.pos_distribution,
        )
        vocab_overlap = self.similarity_engine.vocabulary_overlap(
            text_1,
            text_2,
        )

        # Entity Overlap & Jaccard score
        entity_overlap = self._compare_entities(
            analysis_1.entities,
            analysis_2.entities,
        )
        all_ent_1 = {e.lower() for ents in analysis_1.entities.values() for e in ents}
        all_ent_2 = {e.lower() for ents in analysis_2.entities.values() for e in ents}
        ent_jaccard = self.similarity_engine.jaccard_similarity(all_ent_1, all_ent_2)

        # Topic Alignment & Score
        topic_alignment = self._compare_topics(
            analysis_1.topics,
            analysis_2.topics,
        )
        topic_scores = [t.alignment_score for t in topic_alignment]
        topic_sim = round(sum(topic_scores) / max(1, len(topic_scores)), 4)

        if is_sem_used and semantic_score is not None:
            overall_score = round(
                0.25 * jaccard_score + 0.25 * cosine_score + 0.25 * semantic_score + 0.15 * topic_sim + 0.1 * ent_jaccard,
                4,
            )
        else:
            overall_score = round(
                0.35 * jaccard_score + 0.35 * cosine_score + 0.15 * topic_sim + 0.15 * ent_jaccard,
                4,
            )

        similarity_scores = SimilarityScores(
            jaccard=jaccard_score,
            cosine=cosine_score,
            semantic=semantic_score if is_sem_used else None,
            is_semantic_used=is_sem_used,
            overall=overall_score,
            keyword_similarity=jaccard_score,
            topic_similarity=topic_sim,
            entity_similarity=ent_jaccard,
            pos_similarity=pos_sim,
            vocabulary_overlap=vocab_overlap,
            abstract_similarity=None,
        )

        # 2. Keyword Comparison
        shared_kw = sorted(list(kw_set_1.intersection(kw_set_2)))
        unique_1 = sorted(list(kw_set_1 - kw_set_2))
        unique_2 = sorted(list(kw_set_2 - kw_set_1))
        union_count = len(kw_set_1.union(kw_set_2))
        kw_overlap_pct = (
            round((len(shared_kw) / union_count) * 100, 2) if union_count > 0 else 0.0
        )

        keyword_comparison = KeywordComparison(
            shared_keywords=shared_kw,
            unique_to_paper_1=unique_1,
            unique_to_paper_2=unique_2,
            overlap_percentage=kw_overlap_pct,
        )

        # Shared specific entity categories
        orgs_1 = {e for e in analysis_1.entities.get("ORG", [])}
        orgs_2 = {e for e in analysis_2.entities.get("ORG", [])}
        shared_orgs = sorted(list({e.title() for e in orgs_1.intersection(orgs_2)}))

        persons_1 = {e for e in analysis_1.entities.get("PERSON", [])}
        persons_2 = {e for e in analysis_2.entities.get("PERSON", [])}
        shared_authors = sorted(list({e.title() for e in persons_1.intersection(persons_2)}))

        gpes_1 = {e for e in analysis_1.entities.get("GPE", []) + analysis_1.entities.get("LOC", [])}
        gpes_2 = {e for e in analysis_2.entities.get("GPE", []) + analysis_2.entities.get("LOC", [])}
        shared_locations = sorted(list({e.title() for e in gpes_1.intersection(gpes_2)}))

        shared_tech_terms = sorted(list({kw.title() for kw in shared_kw if " " in kw or len(kw) > 6}))

        # Shared topic keywords
        top_kws_1 = {kw for t in analysis_1.topics for kw in t.keywords}
        top_kws_2 = {kw for t in analysis_2.topics for kw in t.keywords}
        shared_topics = sorted(list({kw.title() for kw in top_kws_1.intersection(top_kws_2)}))

        # 5. POS Tag Comparison
        pos_comparison = self._compare_pos(
            analysis_1.pos_distribution,
            analysis_2.pos_distribution,
        )

        # 6. Statistics Comparison
        word_diff = abs(analysis_1.word_count - analysis_2.word_count)
        sent_diff = abs(analysis_1.sentence_count - analysis_2.sentence_count)
        statistics_comparison = StatisticsComparison(
            paper_1_word_count=analysis_1.word_count,
            paper_2_word_count=analysis_2.word_count,
            paper_1_sentence_count=analysis_1.sentence_count,
            paper_2_sentence_count=analysis_2.sentence_count,
            word_count_diff=word_diff,
            sentence_count_diff=sent_diff,
        )

        # 7. Section Comparison
        section_comparison = self._compare_sections(
            analysis_1.sections,
            analysis_2.sections,
        )

        # 8. Summary Comparison
        summary_comparison = SummaryComparison(
            paper_1_summary=analysis_1.summary,
            paper_2_summary=analysis_2.summary,
        )

        return ComparisonResult(
            paper_1_id=paper_id_1,
            paper_2_id=paper_id_2,
            paper_1_title=analysis_1.title,
            paper_2_title=analysis_2.title,
            similarity_scores=similarity_scores,
            keyword_comparison=keyword_comparison,
            entity_overlap=entity_overlap,
            topic_alignment=topic_alignment,
            pos_comparison=pos_comparison,
            statistics_comparison=statistics_comparison,
            section_comparison=section_comparison,
            summary_comparison=summary_comparison,
            overall_score=overall_score,
            shared_organizations=shared_orgs,
            shared_authors=shared_authors,
            shared_locations=shared_locations,
            shared_technical_terms=shared_tech_terms,
            shared_topics=shared_topics,
            unique_entities_paper_1=sorted(list(all_ent_1 - all_ent_2))[:20],
            unique_entities_paper_2=sorted(list(all_ent_2 - all_ent_1))[:20],
        )


    def _compare_entities(
        self,
        entities_1: Dict[str, List[str]],
        entities_2: Dict[str, List[str]],
    ) -> List[EntityOverlapItem]:
        """Compute side-by-side entity overlaps per label."""
        all_labels = sorted(
            list(set(entities_1.keys()).union(set(entities_2.keys()))),
        )
        result: List[EntityOverlapItem] = []

        for label in all_labels:
            list_1 = entities_1.get(label, [])
            list_2 = entities_2.get(label, [])
            set_1 = {e.lower() for e in list_1}
            set_2 = {e.lower() for e in list_2}

            shared = sorted(list(set_1.intersection(set_2)))
            union_len = len(set_1.union(set_2))
            overlap_pct = (
                round((len(shared) / union_len) * 100, 2) if union_len > 0 else 0.0
            )

            result.append(
                EntityOverlapItem(
                    label=label,
                    shared_entities=shared,
                    paper_1_count=len(list_1),
                    paper_2_count=len(list_2),
                    overlap_percentage=overlap_pct,
                ),
            )

        return result

    def _compare_topics(
        self,
        topics_1: List,
        topics_2: List,
    ) -> List[TopicAlignmentItem]:
        """Match LDA topics based on keyword overlap."""
        result: List[TopicAlignmentItem] = []

        for t1 in topics_1:
            if hasattr(t1, "keywords"):
                kw_1 = getattr(t1, "keywords", [])
            else:
                kw_1 = t1.get("keywords", [])

            if hasattr(t1, "topic_id"):
                t1_id = getattr(t1, "topic_id", 0)
            else:
                t1_id = t1.get("topic_id", 0)

            best_match_id = 0
            best_match_kw: List[str] = []
            best_score = -1.0

            for t2 in topics_2:
                if hasattr(t2, "keywords"):
                    kw_2 = getattr(t2, "keywords", [])
                else:
                    kw_2 = t2.get("keywords", [])

                if hasattr(t2, "topic_id"):
                    t2_id = getattr(t2, "topic_id", 0)
                else:
                    t2_id = t2.get("topic_id", 0)

                score = self.similarity_engine.jaccard_similarity(kw_1, kw_2)
                if score > best_score:
                    best_score = score
                    best_match_id = t2_id
                    best_match_kw = kw_2

            result.append(
                TopicAlignmentItem(
                    topic_1_id=t1_id,
                    topic_1_keywords=kw_1,
                    topic_2_id=best_match_id,
                    topic_2_keywords=best_match_kw,
                    alignment_score=max(0.0, best_score),
                ),
            )

        return result

    def _compare_pos(
        self,
        pos_1: Dict[str, int],
        pos_2: Dict[str, int],
    ) -> List[POSComparisonItem]:
        """Compute POS distribution differences."""
        all_tags = sorted(list(set(pos_1.keys()).union(set(pos_2.keys()))))
        result: List[POSComparisonItem] = []

        for tag in all_tags:
            c1 = pos_1.get(tag, 0)
            c2 = pos_2.get(tag, 0)
            result.append(
                POSComparisonItem(
                    pos_tag=tag,
                    paper_1_count=c1,
                    paper_2_count=c2,
                    diff=abs(c1 - c2),
                ),
            )

        return result

    def _compare_sections(
        self,
        sec_1: Dict[str, str],
        sec_2: Dict[str, str],
    ) -> List[SectionComparisonItem]:
        """Compute section presence comparison."""
        all_sec = sorted(list(set(sec_1.keys()).union(set(sec_2.keys()))))
        result: List[SectionComparisonItem] = []

        for name in all_sec:
            result.append(
                SectionComparisonItem(
                    section_name=name,
                    present_in_paper_1=name in sec_1,
                    present_in_paper_2=name in sec_2,
                ),
            )

        return result


comparison_service = ComparisonService()
