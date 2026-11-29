"""POS Tagger module — Phase 3.

Provides POS tagging using spaCy and generates universal POS tag frequency distributions.
"""

from typing import Dict, List, Tuple

import spacy


class POSTagger:
    """POS Tagger class wrapping spaCy universal POS tags."""

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """Initialize spaCy pipeline."""
        try:
            self.nlp = spacy.load(spacy_model)
        except Exception:
            self.nlp = None

    def tag_text(self, text: str) -> List[Tuple[str, str]]:
        """Tag input text returning list of (token, pos_tag) pairs.

        Args:
            text: Input text string.

        Returns:
            List of (word, POS_tag) tuples.
        """
        if not text or not text.strip():
            return []
        if self.nlp:
            doc = self.nlp(text)
            return [(token.text, token.pos_) for token in doc if not token.is_space]
        # Fallback simple tagger
        return [(w, "NOUN") for w in text.split() if w.strip()]

    def get_pos_distribution(self, text: str) -> Dict[str, int]:
        """Compute frequency distribution of POS tags.

        Args:
            text: Input text string.

        Returns:
            Dictionary of POS tag -> count.
        """
        tagged = self.tag_text(text)
        dist: Dict[str, int] = {}
        for _, tag in tagged:
            dist[tag] = dist.get(tag, 0) + 1
        return dist
