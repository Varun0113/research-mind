"""Visualization service — Phase 5: Chart Data Generator.

Transforms stored AnalysisResult and ComparisonResult models into chart-ready JSON payloads.
Rule Visualization: Returns structured JSON ready for Recharts and Plotly components without frontend client-side transformation.
"""

from typing import Any, Dict, List

from app.models.analysis import AnalysisResult
from app.models.comparison import ComparisonResult


class VisualizationService:
    """Service formatting analysis and comparison metrics into chart-ready JSON payloads."""

    def get_word_frequency_data(
        self, analysis: AnalysisResult, limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get top word frequency data for Recharts BarChart.

        Returns:
            List of dicts: [{ "word": str, "count": int }]
        """
        top_words = analysis.top_words[:limit]
        return [{"word": item.word, "count": item.count} for item in top_words]

    def get_keyword_data(
        self, analysis: AnalysisResult, limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get TF-IDF keyword scores for Recharts BarChart.

        Returns:
            List of dicts: [{ "keyword": str, "score": float }]
        """
        keywords = analysis.keywords[:limit]
        return [{"keyword": k.keyword, "score": round(k.score, 4)} for k in keywords]

    def get_pos_data(self, analysis: AnalysisResult) -> List[Dict[str, Any]]:
        """Get Universal POS tag distribution for Recharts / Plotly.

        Returns:
            List of dicts: [{ "pos": str, "count": int, "percentage": float }]
        """
        total = sum(analysis.pos_distribution.values()) or 1
        return [
            {
                "pos": pos,
                "count": count,
                "percentage": round((count / total) * 100, 2),
            }
            for pos, count in analysis.pos_distribution.items()
        ]

    def get_topic_data(self, analysis: AnalysisResult) -> List[Dict[str, Any]]:
        """Get LDA topic distribution data for Recharts / Plotly.

        Returns:
            List of dicts: [{ "topic_id": int, "topic_name": str, "keywords": List[str], "weight": float }]
        """
        return [
            {
                "topic_id": t.topic_id,
                "topic_name": f"Topic #{t.topic_id + 1}",
                "keywords": t.keywords,
                "weight": getattr(t, "weight", 1.0),
            }
            for t in analysis.topics
        ]

    def get_similarity_radar_data(
        self, comparison: ComparisonResult
    ) -> List[Dict[str, Any]]:
        """Get multi-metric similarity scores for Recharts RadarChart.

        Returns:
            List of dicts: [{ "metric": str, "score": float, "fullMark": 100 }]
        """
        scores = comparison.similarity_scores
        return [
            {
                "metric": "Keyword Jaccard",
                "score": round(scores.get("keyword_jaccard", 0.0) * 100, 1),
                "fullMark": 100,
            },
            {
                "metric": "Cosine Similarity",
                "score": round(scores.get("cosine_similarity", 0.0) * 100, 1),
                "fullMark": 100,
            },
            {
                "metric": "Topic Alignment",
                "score": round(scores.get("topic_alignment", 0.0) * 100, 1),
                "fullMark": 100,
            },
            {
                "metric": "Keyword Overlap",
                "score": round(
                    comparison.keyword_comparison.get("overlap_percentage", 0.0), 1
                ),
                "fullMark": 100,
            },
            {
                "metric": "Entity Match",
                "score": round(
                    (
                        len(comparison.entity_overlap) * 20.0
                        if comparison.entity_overlap
                        else 0.0
                    ),
                    1,
                ),
                "fullMark": 100,
            },
        ]

    def get_statistics_overview(self, analysis: AnalysisResult) -> Dict[str, Any]:
        """Get consolidated statistics overview for Dashboard analytics workspace.

        Returns:
            Dict of statistical metrics.
        """
        stats = analysis.statistics
        total_words = getattr(stats, "word_count", analysis.word_count)
        unique_words = getattr(stats, "unique_words", 0)
        sent_count = getattr(stats, "sentence_count", analysis.sentence_count)
        avg_sentence_len = getattr(stats, "avg_sentence_length", 0.0)

        vocab_density = (
            round((unique_words / total_words) * 100, 2) if total_words > 0 else 0.0
        )

        return {
            "paper_id": analysis.paper_id,
            "title": analysis.title,
            "page_count": analysis.page_count,
            "word_count": total_words,
            "sentence_count": sent_count,
            "unique_words": unique_words,
            "vocabulary_density": vocab_density,
            "avg_word_length": avg_sentence_len,
            "processing_time_ms": analysis.processing_time_ms,
        }


visualization_service = VisualizationService()
