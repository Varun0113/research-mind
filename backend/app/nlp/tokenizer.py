import re
from typing import List, Tuple

import nltk
import spacy

try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt", quiet=True)

try:
    nltk.data.find("tokenizers/punkt_tab")
except LookupError:
    nltk.download("punkt_tab", quiet=True)


ABBREVIATIONS = [
    r"\be\.g\.",
    r"\bi\.e\.",
    r"\bet\s+al\.",
    r"\bfig\.",
    r"\bfigs\.",
    r"\beq\.",
    r"\bref\.",
    r"\bdr\.",
    r"\bprof\.",
    r"\bvs\.",
    r"\bcf\.",
    r"\bvol\.",
    r"\bno\.",
    r"\bpp\.",
    r"\bp\.",
    r"\bsec\.",
    r"\btab\.",
    r"\bdept\.",
    r"\buniv\.",
]


class NLPTokenizer:
    """Tokenizer class for robust scientific sentence splitting and word tokenization."""

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        """Initialize spaCy pipeline if available."""
        try:
            self.nlp = spacy.load(spacy_model)
        except Exception:
            self.nlp = None

    def tokenize_sentences(self, text: str) -> List[str]:
        """Split text into sentences with strict preservation of decimals, abbreviations, and citations.

        Args:
            text: Raw or clean input text.

        Returns:
            List of complete, non-fragmented sentence strings.
        """
        if not text or not text.strip():
            return []

        clean_text = text.strip()

        # Step 1: Use spaCy sentence segmenter if available
        raw_sentences: List[str] = []
        if self.nlp:
            try:
                # Process in chunks if extremely large to prevent OOM
                doc = self.nlp(clean_text[:500000])
                raw_sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]
            except Exception:
                raw_sentences = []

        if not raw_sentences:
            try:
                raw_sentences = nltk.sent_tokenize(clean_text)
            except Exception:
                # Regex fallback that protects decimal numbers (\d+\.\d+) and common abbreviations
                protected = clean_text
                for idx, abbr in enumerate(ABBREVIATIONS):
                    protected = re.sub(abbr, f"__ABBR_{idx}__", protected, flags=re.IGNORECASE)
                # Protect decimals
                protected = re.sub(r"(\d+)\.(\d+)", r"\1__DECIMAL__\2", protected)
                splits = re.split(r"(?<=[.!?])\s+", protected)
                restored = []
                for s in splits:
                    s_res = s.replace("__DECIMAL__", ".")
                    for idx, abbr in enumerate(ABBREVIATIONS):
                        plain_abbr = abbr.replace(r"\b", "").replace(r"\.", ".").replace(r"\s+", " ")
                        s_res = s_res.replace(f"__ABBR_{idx}__", plain_abbr)
                    restored.append(s_res.strip())
                raw_sentences = restored

        # Step 2: Post-process to heal any fragments split across numbers, percentages, or decimals
        # e.g., "accuracy of 96." + "2% on benchmark" -> "accuracy of 96.2% on benchmark"
        # or sentences ending with an abbreviation followed by a lowercase word
        healed_sentences: List[str] = []
        idx = 0
        n_sents = len(raw_sentences)

        while idx < n_sents:
            current = raw_sentences[idx].strip()
            idx += 1
            if not current:
                continue

            # Look ahead: if next fragment is a continuation, merge into current
            while idx < n_sents:
                next_frag = raw_sentences[idx].strip()
                if not next_frag:
                    idx += 1
                    continue

                ends_with_abbr = any(re.search(rf"{abbr}$", current, re.IGNORECASE) for abbr in ABBREVIATIONS)
                ends_with_num = bool(re.search(r"\d+\.$", current))
                starts_with_continuation = bool(
                    re.match(r"^(?:[a-z0-9%]|%|\)|\]|,\s*[a-z])", next_frag)
                )

                if (ends_with_abbr or ends_with_num or starts_with_continuation) and not current.endswith(("\n\n", ".\n\n")):
                    current = f"{current} {next_frag}"
                    idx += 1
                else:
                    break

            # Filter out single-word noise or unclosed fragments
            if len(current) >= 15 and len(current.split()) >= 3:
                healed_sentences.append(current)

        return healed_sentences

    def tokenize_words(self, text: str) -> List[str]:
        """Tokenize text into words/tokens using spaCy or fallback.

        Args:
            text: Input text string.

        Returns:
            List of word tokens.
        """
        if not text or not text.strip():
            return []
        if self.nlp:
            doc = self.nlp(text)
            return [token.text for token in doc if not token.is_space]
        return [w for w in text.split() if w.strip()]

    def get_counts(self, text: str) -> Tuple[int, int, int]:
        """Calculate token count, sentence count, and paragraph count.

        Args:
            text: Input text string.

        Returns:
            Tuple of (token_count, sentence_count, paragraph_count).
        """
        if not text or not text.strip():
            return 0, 0, 0

        sentences = self.tokenize_sentences(text)
        tokens = self.tokenize_words(text)

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        paragraph_count = max(len(paragraphs), 1 if text.strip() else 0)

        return len(tokens), len(sentences), paragraph_count
