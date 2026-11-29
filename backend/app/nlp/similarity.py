"""Similarity Engine — Phase 4: Comparison Workspace & Similarity Engine.

Computes similarity metrics between text documents:
1. Keyword Jaccard Similarity (|A ∩ B| / |A ∪ B|)
2. TF-IDF Cosine Similarity
3. Semantic Similarity (SentenceTransformers with Cosine fallback)

Rule PY-01: Type hints are mandatory.
Rule PY-02: Docstrings are mandatory.
"""

from typing import Iterable, Set, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SimilarityEngine:
    """Engine for computing document similarity metrics."""

    @staticmethod
    def jaccard_similarity(
        set_a: Iterable[str],
        set_b: Iterable[str],
    ) -> float:
        """Calculate Jaccard similarity coefficient between term sets.

        Formula: J(A, B) = |A ∩ B| / |A ∪ B|

        Args:
            set_a: First collection of terms.
            set_b: Second collection of terms.

        Returns:
            Float value between 0.0 and 1.0.
        """
        s_a: Set[str] = {str(item).strip().lower() for item in set_a if item}
        s_b: Set[str] = {str(item).strip().lower() for item in set_b if item}

        if not s_a and not s_b:
            return 1.0
        if not s_a or not s_b:
            return 0.0

        intersection = s_a.intersection(s_b)
        union = s_a.union(s_b)

        return round(float(len(intersection) / len(union)), 4)

    @staticmethod
    def cosine_similarity_text(text_a: str, text_b: str) -> float:
        """Calculate TF-IDF Cosine similarity between two text strings.

        Fits a unified TfidfVectorizer across both documents to build a
        shared vocabulary before computing cosine similarity.

        Args:
            text_a: Full text of first document.
            text_b: Full text of second document.

        Returns:
            Float value between 0.0 and 1.0.
        """
        str_a = text_a.strip() if text_a else ""
        str_b = text_b.strip() if text_b else ""

        if not str_a and not str_b:
            return 1.0
        if not str_a or not str_b:
            return 0.0
        if str_a == str_b:
            return 1.0

        try:
            vectorizer = TfidfVectorizer(stop_words="english")
            tfidf_matrix = vectorizer.fit_transform([str_a, str_b])
            sim_matrix = cosine_similarity(
                tfidf_matrix[0:1],
                tfidf_matrix[1:2],
            )
            score = float(sim_matrix[0][0])
            return round(max(0.0, min(1.0, score)), 4)
        except Exception:
            return 0.0

    @staticmethod
    def semantic_similarity_text(
        text_a: str,
        text_b: str,
    ) -> Tuple[float, bool]:
        """Calculate Semantic similarity using SentenceTransformers.

        If SentenceTransformers package is not installed or fails,
        automatically falls back to TF-IDF Cosine Similarity score.

        Args:
            text_a: Full text of first document.
            text_b: Full text of second document.

        Returns:
            Tuple of (similarity_score: float, is_semantic_used: bool).
        """
        str_a = text_a.strip() if text_a else ""
        str_b = text_b.strip() if text_b else ""

        if not str_a and not str_b:
            return 1.0, True
        if not str_a or not str_b:
            return 0.0, True

        try:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer("all-MiniLM-L6-v2")
            embeddings = model.encode([str_a, str_b])
            sim = cosine_similarity(
                [embeddings[0]],
                [embeddings[1]],
            )
            score = float(sim[0][0])
            return round(max(0.0, min(1.0, score)), 4), True
        except (ImportError, Exception):
            # Fall back to TF-IDF Cosine Similarity
            fallback_score = SimilarityEngine.cosine_similarity_text(
                str_a,
                str_b,
            )
            return fallback_score, False

    @staticmethod
    def pos_similarity(pos_1: dict[str, int], pos_2: dict[str, int]) -> float:
        """Calculate Cosine similarity between POS tag distribution vectors."""
        all_tags = sorted(list(set(pos_1.keys()).union(set(pos_2.keys()))))
        if not all_tags:
            return 1.0

        v1 = [float(pos_1.get(t, 0)) for t in all_tags]
        v2 = [float(pos_2.get(t, 0)) for t in all_tags]

        try:
            sim = cosine_similarity([v1], [v2])
            score = float(sim[0][0])
            return round(max(0.0, min(1.0, score)), 4)
        except Exception:
            return 0.0

    @staticmethod
    def vocabulary_overlap(text_a: str, text_b: str) -> float:
        """Calculate Jaccard similarity of all unique vocabulary words."""
        words_a = {w.lower() for w in text_a.split() if len(w) >= 3}
        words_b = {w.lower() for w in text_b.split() if len(w) >= 3}
        return SimilarityEngine.jaccard_similarity(words_a, words_b)

