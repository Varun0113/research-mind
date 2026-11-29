"""Sentence Integrity Validation module — ResearchMind NLP Studio.

Enforces strict extractive sentence integrity guarantees:
1. Complete Sentence Validation — Rejects fragments caused by PDF extraction,
   column ordering, line-wrapping, OCR, or page boundaries.
2. Context-Aware First-Character Checking — Does NOT naively reject lowercase.
   Permits legitimate scientific terms (e.g., 'e.g.', 'i.e.', 'et al.', 'β-carotene',
   'α-decay', 'μ-controller', 'COVID-19', 'AI-based', chemical formulas).
3. Punctuation & Bracket Parity — Verifies bracket and quotation balance. Rejects
   unmatched closing parentheses/brackets or sentences starting with closing syntax
   (e.g., 'radar, and ground stations) to improve...').
4. Dangling Conjunction & Fragment Rejection — Disallows sentences starting with
   loose conjunctions or continuation clauses that clearly belong to a previous sentence.
5. Previous/Next Sentence Relationship — Cross-references sentence boundaries to
   prevent mid-sentence splits.
"""

from collections import Counter
import logging
import re
from typing import Optional, Set, Tuple

logger = logging.getLogger(__name__)

# Valid lowercase prefixes or scientific tokens that legitimately start sentences in research papers
VALID_SCIENTIFIC_LOWERCASE_PREFIXES = [
    r"^e\.g\.",
    r"^i\.e\.",
    r"^et\s+al\.",
    r"^cf\.",
    r"^vs\.",
    r"^[αβγδεζηθικλμνξοπρστυφχψω]\b",
    r"^[αβγδεζηθικλμνξοπρστυφχψω]-",
    r"^[a-z]+-[A-Z0-9]",  # e.g., cis-NAT, p-value, mRNA, tRNA, miRNA, cDNA
    r"^(?:mRNA|tRNA|rRNA|miRNA|siRNA|cDNA|p-value|t-statistic|k-nearest|k-means|k-fold)\b",
    r"^[0-9]+(?:\.[0-9]+)?(?:\s*[%a-zA-Z]+)?\b",  # Starts with number/metric e.g. "95.4% of samples..."
]

# Obvious fragment starter tokens that indicate a continuation of prior text
FRAGMENT_START_PATTERNS = [
    # Starts with punctuation or closing brackets/quotes
    r"^[\)\]\}\,\;\:\.\—\–\-]",
    # Starts with closing parenthesis/bracket after words, e.g. "radar, and ground stations)..."
    r"^[a-z0-9\s,\'\"]+[\)\]\}]",
    # Loose conjunctions/continuation words that clearly continue an unfinished clause
    r"(?i)^(?:and|or|but|nor|so that|so|yet despite|yet|because|whereas|wherein|whereby|which|who|whom|whose)\s+",
    # Relative pronouns or gerund continuation
    r"^(?:indicating|demonstrating|suggesting|showing|yielding|resulting|highlighting|leading|enabling|providing)\s+[a-z]",
    # Lowercase continuations such as "capabilities are changing...", "deepens, the scope..."
    r"^[a-z]{3,}\s*,?\s+(?:are|is|were|was|will|the|a|an|to|of|in|for|on|with|by|at|from)\b",
]

# Terminal characters for valid English sentences
VALID_TERMINAL_PUNCTUATION = (".", "!", "?")


class SentenceIntegrityValidator:
    """Validates whether an extracted candidate sentence is a genuine, complete source sentence."""

    def __init__(self, min_words: int = 5, min_chars: int = 25, max_chars: int = 700):
        """Initialize sentence integrity validator.

        Args:
            min_words: Minimum word count for a complete sentence.
            min_chars: Minimum character length.
            max_chars: Maximum character length.
        """
        self.min_words = min_words
        self.min_chars = min_chars
        self.max_chars = max_chars

    def check_bracket_and_quote_balance(self, text: str) -> Tuple[bool, float, Optional[str]]:
        """Verify that brackets and quotes in the candidate sentence are properly balanced.

        A candidate like 'radar, and ground stations) to improve...' fails because
        it contains an orphaned closing bracket without matching opening bracket.
        """
        # Count bracket pairs
        open_paren = text.count("(")
        close_paren = text.count(")")
        open_bracket = text.count("[")
        close_bracket = text.count("]")
        open_brace = text.count("{")
        close_brace = text.count("}")

        # Check closing before opening
        # If there is a close bracket before any open bracket, it's a definite fragment
        first_close_p = text.find(")")
        first_open_p = text.find("(")
        if first_close_p != -1 and (first_open_p == -1 or first_close_p < first_open_p):
            return False, 0.0, "Closing parenthesis without opening parenthesis"

        first_close_b = text.find("]")
        first_open_b = text.find("[")
        if first_close_b != -1 and (first_open_b == -1 or first_close_b < first_open_b):
            return False, 0.0, "Closing square bracket without opening bracket"

        # Check net bracket parity (strict)
        if open_paren != close_paren:
            return False, 0.0, f"Unbalanced parentheses ({open_paren} vs {close_paren})"

        if open_bracket != close_bracket:
            return False, 0.0, f"Unbalanced square brackets ({open_bracket} vs {close_bracket})"

        if open_brace != close_brace:
            return False, 0.0, "Unbalanced curly braces"

        # Check quote parity for double quotes
        dquotes = text.count('"')
        if dquotes % 2 != 0:
            # Single hanging quote
            return True, 0.90, "Odd number of double quotation marks"

        return True, 1.0, None

    def is_valid_start_token(self, text: str) -> Tuple[bool, Optional[str]]:
        """Validate if the sentence start is syntactically legitimate.

        Uses scientific context rather than a naive char[0].islower() check.

        Returns:
            Tuple of (is_valid_start, reason)
        """
        s = text.strip()
        if not s:
            return False, "Empty sentence"

        # 1. Reject if begins with punctuation or closing brackets
        if re.match(r"^[\)\]\}\,\;\:\.\—\–\-\/\\\*\#\$\@\%\&]", s):
            return False, f"Begins with illegal leading punctuation/bracket: '{s[:5]}'"

        # 2. Check if begins with closing parenthesis/bracket after short text
        # e.g., "radar, and ground stations) to improve..."
        if re.match(r"^[^\(]*\)", s):
            return False, "Contains isolated closing parenthesis before opening parenthesis"
        if re.match(r"^[^\[]*\]", s):
            return False, "Contains isolated closing bracket before opening bracket"

        # 3. Check for obvious fragment continuations
        for pat in FRAGMENT_START_PATTERNS:
            if re.search(pat, s):
                return False, f"Matches fragment continuation pattern: '{s[:35]}...'"

        # 4. Check lowercase start
        first_char = s[0]
        if first_char.islower():
            # Check if permitted by scientific lowercase exceptions
            is_permitted = False
            for pat in VALID_SCIENTIFIC_LOWERCASE_PREFIXES:
                if re.search(pat, s):
                    is_permitted = True
                    break

            if not is_permitted:
                return False, f"Begins with non-scientific lowercase word: '{s.split()[0]}'"

        return True, None

    def validate_sentence(
        self,
        sentence: str,
        prev_sentence: Optional[str] = None,
        next_sentence: Optional[str] = None,
    ) -> Tuple[bool, float, Optional[str]]:
        """Validate complete sentence integrity with multi-signal score.

        Signals checked:
        - Word count and length bounds
        - Valid start token (scientific-aware)
        - Valid terminal punctuation
        - Bracket and quote balance
        - Alphabetic and symbol ratios
        - Disjoint fragment continuation check against previous sentence

        Args:
            sentence: The candidate sentence text.
            prev_sentence: Preceding sentence text in document, if available.
            next_sentence: Succeeding sentence text in document, if available.

        Returns:
            Tuple of (is_valid: bool, integrity_score: float, rejection_reason: Optional[str])
        """
        s = sentence.strip()

        # 1. Length validation
        if len(s) < self.min_chars:
            return False, 0.0, f"Too short ({len(s)} chars < {self.min_chars})"
        if len(s) > self.max_chars:
            return False, 0.0, f"Too long ({len(s)} chars > {self.max_chars})"

        words = s.split()
        if len(words) < self.min_words:
            return False, 0.0, f"Too few words ({len(words)} < {self.min_words})"

        # 2. Terminal punctuation validation
        # Valid complete sentences must end in '.', '!', '?', or terminal quote/bracket after punctuation
        has_valid_terminal = False
        if s.endswith(VALID_TERMINAL_PUNCTUATION):
            has_valid_terminal = True
        elif len(s) >= 2 and s[-1] in ('"', "'", ")", "]") and s[-2] in VALID_TERMINAL_PUNCTUATION:
            has_valid_terminal = True

        if not has_valid_terminal:
            return False, 0.0, f"Missing terminal sentence punctuation: ends with '{s[-1]}'"

        # 3. Start token validation (non-naive)
        start_valid, start_reason = self.is_valid_start_token(s)
        if not start_valid:
            return False, 0.0, start_reason

        # 4. Bracket & quote parity
        bracket_valid, bracket_penalty, bracket_reason = self.check_bracket_and_quote_balance(s)
        if not bracket_valid:
            return False, 0.0, bracket_reason

        # 5. Character ratios (must be legitimate prose)
        alpha_count = sum(1 for c in s if c.isalpha())
        digit_count = sum(1 for c in s if c.isdigit())
        total_chars = len(s)

        alpha_ratio = alpha_count / max(1, total_chars)
        digit_ratio = digit_count / max(1, total_chars)

        if alpha_ratio < 0.50:
            return False, 0.0, f"Low alphabetic ratio ({alpha_ratio:.2f} < 0.50)"
        if digit_ratio > 0.35:
            return False, 0.0, f"High digit ratio ({digit_ratio:.2f} > 0.35)"

        # 6. Previous sentence context validation
        if prev_sentence:
            prev_clean = prev_sentence.strip()
            # If previous sentence does not end with terminal punctuation, this might be an orphaned tail
            if prev_clean and not prev_clean.endswith(VALID_TERMINAL_PUNCTUATION) and not (
                len(prev_clean) >= 2 and prev_clean[-1] in ('"', "'", ")", "]") and prev_clean[-2] in VALID_TERMINAL_PUNCTUATION
            ):
                # Check if this sentence appears to be a tail
                if s and s[0].islower():
                    return False, 0.0, "Orphaned continuation of unfinished previous sentence"

        # Calculate final composite integrity score (0.0 to 1.0)
        base_score = 0.95
        base_score *= bracket_penalty

        if s[0].isupper() and s.endswith(VALID_TERMINAL_PUNCTUATION):
            base_score = min(1.0, base_score + 0.05)

        return True, round(base_score, 2), None

    def is_continuation_of_previous(self, prev_text: str, curr_text: str) -> bool:
        """Check if curr_text is syntactically an unfinished continuation of prev_text."""
        p = prev_text.strip()
        c = curr_text.strip()
        if not p or not c:
            return False

        # If prev_text doesn't end with terminal punctuation
        if not p.endswith(VALID_TERMINAL_PUNCTUATION):
            return True

        # If curr_text starts with lowercase or continuation
        if c[0].islower() and not any(re.search(pat, c) for pat in VALID_SCIENTIFIC_LOWERCASE_PREFIXES):
            return True

        if c.startswith((")", "]", "}", ",", ";", ":")):
            return True

        return False


# Singleton instance
sentence_validator = SentenceIntegrityValidator()
