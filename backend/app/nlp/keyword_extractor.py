"""Keyword & Technical Phrase Extractor module — Phase 3 & Phase 6.

Extracts top N technical keyphrases (1-grams, 2-grams, 3-grams) using TF-IDF vectorization,
multi-word phrase boosting, and domain phrase classification.

Rule C-01: Pure NLP module.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

import re
from collections import Counter
from typing import Dict, List, Tuple

from sklearn.feature_extraction.text import TfidfVectorizer

from app.nlp.stopwords import StopwordManager

# Domain keyword category classifiers
CATEGORY_PATTERNS: Dict[str, List[str]] = {
    "Model & Algorithm": [
        "network",
        "transformer",
        "bert",
        "resnet",
        "cnn",
        "rnn",
        "lstm",
        "gan",
        "encoder",
        "decoder",
        "classifier",
        "regressor",
        "forest",
        "svm",
        "algorithm",
        "model",
        "attention",
    ],
    "Technology & Framework": [
        "pytorch",
        "tensorflow",
        "keras",
        "spacy",
        "scikit",
        "python",
        "cuda",
        "gpu",
        "api",
        "framework",
        "library",
        "pipeline",
        "database",
        "sql",
        "architecture",
    ],
    "Dataset & Metric": [
        "dataset",
        "imagenet",
        "benchmark",
        "accuracy",
        "f1",
        "precision",
        "recall",
        "loss",
        "baseline",
        "corpus",
        "evaluation",
        "score",
        "metric",
        "sample",
    ],
    "Domain & Concept": [
        "learning",
        "classification",
        "segmentation",
        "processing",
        "intelligence",
        "analysis",
        "optimization",
        "detection",
        "extraction",
        "recognition",
        "mining",
    ],
}


class KeywordExtractor:
    """TF-IDF based Keyword & Keyphrase Extractor with multi-word phrase prioritization."""

    def __init__(self, top_n: int = 25) -> None:
        """Initialize keyword extractor with target N count."""
        self.top_n = top_n
        self.stopword_manager = StopwordManager()

    def _is_valid_keyword(self, kw: str) -> bool:
        """Check if keyword term is valid (not purely generic stopwords/digits)."""
        words = kw.lower().split()
        if not words:
            return False

        # Reject generic non-informative words if single word
        generic_single_words = {
            "paper",
            "study",
            "table",
            "figure",
            "page",
            "result",
            "using",
            "used",
            "also",
        }
        if len(words) == 1 and words[0] in generic_single_words:
            return False

        # Every word in phrase must have >= 3 chars and not be a stopword
        valid_words = [
            w for w in words if len(w) >= 3 and not self.stopword_manager.is_stopword(w)
        ]
        return len(valid_words) == len(words)

    def classify_keyword_type(self, kw: str) -> str:
        """Classify keyword phrase into a domain concept category.

        Args:
            kw: Keyphrase string.

        Returns:
            Category name string.
        """
        kw_lower = kw.lower()
        for category, terms in CATEGORY_PATTERNS.items():
            if any(term in kw_lower for term in terms):
                return category
        return "Concept"

    def extract_keywords(
        self, sentences: List[str], top_n: int = None
    ) -> List[Tuple[str, float]]:
        """Extract top N technical keyphrases from sentences.

        Args:
            sentences: List of document sentences.
            top_n: Number of keywords to return (defaults to self.top_n).

        Returns:
            List of (keyword_phrase, tfidf_score) tuples sorted descending.
        """
        n = top_n or self.top_n
        if not sentences:
            return []

        corpus = [s.strip() for s in sentences if s.strip()]
        if not corpus:
            return []

        stopwords_list = list(self.stopword_manager.get_stopwords())

        try:
            vectorizer = TfidfVectorizer(
                ngram_range=(1, 3),
                stop_words=stopwords_list,
                max_features=1500,
                token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
            )
            tfidf_matrix = vectorizer.fit_transform(corpus)
            feature_names = vectorizer.get_feature_names_out()

            scores = tfidf_matrix.sum(axis=0).A1
            raw_candidates = list(zip(feature_names, scores))

            # Filter valid keywords & boost multi-word technical phrases
            filtered_candidates = []
            for kw, score in raw_candidates:
                if self._is_valid_keyword(kw):
                    word_count = len(kw.split())
                    # Multi-word phrase boost (2-grams & 3-grams)
                    boost = (
                        1.4 if word_count == 2 else (1.7 if word_count == 3 else 1.0)
                    )
                    filtered_candidates.append((kw, score * boost))

            filtered_candidates.sort(key=lambda x: x[1], reverse=True)

            final_keywords: List[Tuple[str, float]] = []
            seen_phrases: set = set()

            for kw, score in filtered_candidates:
                kw_title = kw.title()
                if kw.lower() in seen_phrases:
                    continue

                # Avoid standalone unigrams if multi-word phrase already covers it
                words_in_kw = kw.lower().split()
                if len(words_in_kw) == 1:
                    w = words_in_kw[0]
                    if (
                        any(
                            w in seen and len(seen.split()) > 1 for seen in seen_phrases
                        )
                        and len(final_keywords) >= 8
                    ):
                        continue

                final_keywords.append((kw_title, round(float(score), 4)))
                seen_phrases.add(kw.lower())

                if len(final_keywords) >= n:
                    break

            return final_keywords[:n]

        except Exception:
            all_words = []
            for sentence in corpus:
                for word in sentence.split():
                    w = word.lower().strip(".,!?:;\"'()[]")
                    if len(w) >= 3 and not self.stopword_manager.is_stopword(w):
                        all_words.append(w.title())

            counts = Counter(all_words).most_common(n)
            return [(w, float(c)) for w, c in counts]
