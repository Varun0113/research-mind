"""NER module with Normalization & Validation — Phase 3 & Master Intelligence.

Extracts Named Entities using spaCy, applies strict validation rules to eliminate
malformed tokens ('al.', isolated initials, citation fragments), merges variants,
and tracks frequency counts and source page provenance.
"""

from collections import Counter, defaultdict
import logging
import re
from typing import Any, Dict, List, Optional, Set, Tuple

import spacy
from app.models.analysis import EntityItem

logger = logging.getLogger(__name__)

TARGET_LABELS = {
    "PERSON",
    "ORG",
    "GPE",
    "DATE",
    "PRODUCT",
    "EVENT",
    "LAW",
    "WORK_OF_ART",
}

# Known non-person scientific & technical terms mistakenly tagged as PERSON by generic NER
NON_PERSON_TECH_TERMS = {
    "machine learning",
    "deep learning",
    "deepmind",
    "deepmind technologies",
    "artificial intelligence",
    "natural language processing",
    "transformer",
    "transformers",
    "bert",
    "gpt",
    "pytorch",
    "tensorflow",
    "scikit-learn",
    "spacy",
    "gensim",
    "nltk",
    "qml",
    "atom",
    "challenges",
    "neural network",
    "neural networks",
    "convolutional neural network",
    "recurrent neural network",
    "resnet",
    "lstm",
    "gru",
    "reinforcement learning",
    "support vector machine",
    "random forest",
    "cross entropy",
    "gradient descent",
    "backpropagation",
    "attention mechanism",
    "self-attention",
    "multi-head attention",
    "accuracy",
    "precision",
    "recall",
    "f1 score",
    "dataset",
    "corpus",
    "benchmark",
}

# Generic stopwords / invalid initial fragments
INVALID_NAME_FRAGMENTS = {
    "al.",
    "al",
    "et al.",
    "et al",
    "ibid",
    "op cit",
    "vol.",
    "pp.",
    "fig.",
    "table",
    "page",
    "chapter",
    "section",
    "dept",
    "univ",
    "dr.",
    "prof.",
    "mr.",
    "ms.",
    "mrs.",
}


class NERExtractor:
    """Named Entity Recognition extractor with normalization, validation, and page tracking."""

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """Initialize spaCy model."""
        try:
            self.nlp = spacy.load(spacy_model)
            # Increase max length for large documents
            self.nlp.max_length = 5000000
        except Exception:
            self.nlp = None

    def normalize_entity_text(self, text: str) -> str:
        """Clean and normalize raw entity text string."""
        # Strip trailing possessives (e.g. "DeepMind's" -> "DeepMind")
        t = re.sub(r"['’]s$", "", text.strip())
        # Collapse whitespace
        t = re.sub(r"\s+", " ", t)
        # Strip outer punctuation
        t = t.strip(" \t\n\r.,;:()[]{}'\"`*#_")
        return t

    def is_valid_entity(self, text: str, label: str) -> bool:
        """Validate if an entity candidate is genuine or an extraction artifact.

        Args:
            text: Clean candidate string.
            label: Proposed entity label.

        Returns:
            True if valid, False if noise/fragment.
        """
        if not text or len(text) < 2:
            return False

        t_lower = text.lower()

        # Reject known noise fragments
        if t_lower in INVALID_NAME_FRAGMENTS:
            return False

        # Reject pure single/double letter initials e.g. "J.", "Y.", "A.", "K.T.", "R.F."
        if re.match(r"^[A-Za-z]\.?$", text) or re.match(r"^(?:[A-Za-z]\.){1,3}$", text):
            return False

        # Reject pure numbers, ISBN, DOI
        if re.match(r"^[\d\W]+$", text):
            return False
        if re.search(r"(?i)\b(isbn|issn|doi|http|www)\b", text):
            return False

        # Specific validation for PERSON
        if label == "PERSON":
            if t_lower in NON_PERSON_TECH_TERMS:
                return False
            # Reject if text contains digits or special math symbols
            if any(c.isdigit() for c in text) or any(c in "=+<>/\\|[]{}" for c in text):
                return False
            # If single word, must be capitalized and at least 3 letters
            words = text.split()
            if len(words) == 1:
                if len(text) < 3 or not text[0].isupper():
                    return False
            # Reject if contains known words that indicate section or institution
            if any(w in t_lower for w in ["university", "department", "journal", "proceedings", "conference", "institute"]):
                return False

        # Specific validation for ORG
        if label == "ORG":
            if len(text) < 3:
                return False
            if t_lower in INVALID_NAME_FRAGMENTS:
                return False

        return True

    def extract_entities(
        self,
        text: str,
        pages_data: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, List[str]]:
        """Extract entities and group by label with deduplication (backward compatible).

        Args:
            text: Input text string.
            pages_data: Optional page records for page-level provenance.

        Returns:
            Dictionary of label -> list of unique entity strings.
        """
        rich_ents = self.extract_rich_entities(text, pages_data)
        entities: Dict[str, List[str]] = {label: [] for label in TARGET_LABELS}

        for ent in rich_ents:
            if ent.label in entities:
                entities[ent.label].append(ent.name)

        return entities

    def extract_rich_entities(
        self,
        text: str,
        pages_data: Optional[List[Dict[str, Any]]] = None,
    ) -> List[EntityItem]:
        """Extract, normalize, validate, and track occurrences across pages.

        Args:
            text: Full text.
            pages_data: Optional per-page records.

        Returns:
            List of validated EntityItem objects sorted by frequency count descending.
        """
        if not text or not text.strip() or not self.nlp:
            return []

        # Process in chunks if text is large to prevent spaCy memory issues
        chunk_size = 200000
        text_chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]

        raw_candidates: List[Tuple[str, str, int]] = []  # (text, label, approx_char_pos)

        char_offset = 0
        for chunk in text_chunks:
            try:
                doc = self.nlp(chunk)
                for ent in doc.ents:
                    if ent.label_ in TARGET_LABELS:
                        raw_candidates.append((ent.text, ent.label_, char_offset + ent.start_char))
            except Exception as exc:
                logger.warning("spaCy NER chunk processing warning: %s", exc)
            char_offset += len(chunk)

        # Build character-to-page index if pages_data available
        page_char_boundaries: List[Tuple[int, int]] = []  # (end_char, page_num)
        if pages_data:
            cum_chars = 0
            for p in pages_data:
                p_text = p.get("clean_text") or p.get("raw_text") or ""
                cum_chars += len(p_text) + 1
                page_char_boundaries.append((cum_chars, p.get("page_number", 1)))

        def get_page_for_char(char_pos: int) -> int:
            if not page_char_boundaries:
                return 1
            for end_char, p_num in page_char_boundaries:
                if char_pos <= end_char:
                    return p_num
            return page_char_boundaries[-1][1]

        # Aggregate, normalize, and validate
        aggregated: Dict[Tuple[str, str], Dict[str, Any]] = {}

        for raw_name, label, char_pos in raw_candidates:
            norm_name = self.normalize_entity_text(raw_name)

            # Check if term is a known tech term mistakenly tagged as PERSON
            actual_label = label
            if label == "PERSON" and norm_name.lower() in NON_PERSON_TECH_TERMS:
                actual_label = "PRODUCT"

            if not self.is_valid_entity(norm_name, actual_label):
                continue

            key = (norm_name.lower(), actual_label)
            page_num = get_page_for_char(char_pos)

            if key not in aggregated:
                aggregated[key] = {
                    "name": norm_name,
                    "label": actual_label,
                    "count": 0,
                    "pages": set(),
                }

            aggregated[key]["count"] += 1
            aggregated[key]["pages"].add(page_num)

        # Convert to EntityItem list
        result_items: List[EntityItem] = []
        for (low_name, label), data in aggregated.items():
            result_items.append(
                EntityItem(
                    name=data["name"],
                    label=data["label"],
                    count=data["count"],
                    confidence=0.92 if data["count"] > 1 else 0.85,
                    pages=sorted(list(data["pages"])),
                    sections=[],
                )
            )

        # Sort by count descending
        result_items.sort(key=lambda e: e.count, reverse=True)
        return result_items
