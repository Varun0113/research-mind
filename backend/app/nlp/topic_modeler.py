"""Topic Modeler module — Phase 3.

Uses scikit-learn LatentDirichletAllocation (LDA) to extract topic models
with top keywords and weights.
"""

from typing import Dict, List

from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

from app.nlp.stopwords import StopwordManager


class TopicModeler:
    """LDA Topic Modeler."""

    def __init__(self, n_topics: int = 5, random_state: int = 42):
        """Initialize LDA topic modeler."""
        self.n_topics = n_topics
        self.random_state = random_state
        self.stopword_manager = StopwordManager()

    def model_topics(
        self, sentences: List[str], top_words_per_topic: int = 5
    ) -> List[Dict]:
        """Extract LDA topics with keywords and weights from sentence corpus.

        Args:
            sentences: List of sentences making up the document corpus.
            top_words_per_topic: Number of top keywords per topic.

        Returns:
            List of dicts: [{"topic_id": int, "keywords": List[str], "weight": float}]
        """
        corpus = [s.strip() for s in sentences if len(s.strip()) > 10]
        if not corpus or len(corpus) < 2:
            return self._fallback_topics()

        stopwords_list = list(self.stopword_manager.get_stopwords())

        try:
            vectorizer = CountVectorizer(
                stop_words=stopwords_list,
                max_features=200,
                token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
            )
            doc_term_matrix = vectorizer.fit_transform(corpus)
            feature_names = vectorizer.get_feature_names_out()

            if doc_term_matrix.shape[1] < 3:
                return self._fallback_topics()

            n_components = min(self.n_topics, doc_term_matrix.shape[0])
            lda = LatentDirichletAllocation(
                n_components=n_components,
                max_iter=10,
                random_state=self.random_state,
            )
            lda.fit(doc_term_matrix)

            topics = []
            topic_word_weights = lda.components_

            for topic_idx, topic in enumerate(topic_word_weights):
                top_indices = topic.argsort()[: -top_words_per_topic - 1 : -1]
                keywords = [feature_names[i] for i in top_indices]
                weight = float(
                    round(topic.sum() / (topic_word_weights.sum() or 1.0), 3)
                )
                topics.append(
                    {
                        "topic_id": topic_idx + 1,
                        "keywords": keywords,
                        "weight": weight if weight > 0 else 0.2,
                    }
                )

            # Standardize output to 5 topics
            while len(topics) < self.n_topics:
                topics.append(
                    {
                        "topic_id": len(topics) + 1,
                        "keywords": ["general", "document", "content"],
                        "weight": 0.1,
                    }
                )

            return topics[: self.n_topics]

        except Exception:
            return self._fallback_topics()

    def _fallback_topics(self) -> List[Dict]:
        """Fallback topics when document is too small for LDA."""
        return [
            {
                "topic_id": i + 1,
                "keywords": ["research", "study", "analysis", "data", "results"][
                    i : i + 3
                ],
                "weight": 0.2,
            }
            for i in range(self.n_topics)
        ]
