"""Lemmatizer module — Phase 3.

Uses spaCy for lemmatizing tokens while providing options to preserve original text.
"""

from typing import List, Tuple

import spacy


class NLPLemmatizer:
    """Lemmatizer class wrapping spaCy lemmatization."""

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """Initialize spaCy model."""
        try:
            self.nlp = spacy.load(spacy_model)
        except Exception:
            self.nlp = None

    def lemmatize_token(self, word: str) -> str:
        """Lemmatize a single word string.

        Args:
            word: Input word token.

        Returns:
            Lowercased lemma string.
        """
        if not word or not word.strip():
            return ""
        if self.nlp:
            doc = self.nlp(word)
            if doc and len(doc) > 0:
                return doc[0].lemma_.lower()
        return word.lower().strip()

    def lemmatize(
        self, text: str, preserve_original: bool = True
    ) -> Tuple[List[str], List[Tuple[str, str]]]:
        """Lemmatize text and return lemmatized tokens with optional original pairings.

        Args:
            text: Input text string.
            preserve_original: Whether to return pairs of (original_word, lemma).

        Returns:
            Tuple of (list_of_lemmas, list_of_tuples_(original, lemma)).
        """
        if not text or not text.strip():
            return [], []

        if self.nlp:
            doc = self.nlp(text)
            lemmas = []
            pairs = []
            for token in doc:
                if token.is_space or token.is_punct:
                    continue
                lemma = token.lemma_.lower()
                lemmas.append(lemma)
                if preserve_original:
                    pairs.append((token.text, lemma))
            return lemmas, pairs

        # Fallback simple whitespace split
        words = [w.strip() for w in text.split() if w.strip()]
        lemmas = [w.lower() for w in words]
        pairs = list(zip(words, lemmas)) if preserve_original else []
        return lemmas, pairs
