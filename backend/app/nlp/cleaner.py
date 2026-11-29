"""Text cleaning / normalization module — Phase 2 & Document-Level Quality Engine.

Module responsibility: Normalize raw extracted PDF text, detect & eliminate
document-level repeated headers/footers, remove publisher boilerplate, while
preserving legitimate scientific content, formulas, acronyms, and original casing.
"""

from collections import Counter
import logging
import re
from typing import Any, Dict, List, Optional, Set, Tuple
import unicodedata

from app.nlp.sentence_validator import sentence_validator

logger = logging.getLogger(__name__)


class TextCleaner:
    """Normalize raw PDF text and eliminate document-level repeated boilerplate."""

    def detect_repetitive_headers_footers(
        self, pages_data: List[Dict[str, Any]], threshold_ratio: float = 0.05, min_occurrences: int = 4
    ) -> Set[str]:
        """Detect lines that appear repeatedly in header/footer positions across document pages.

        Args:
            pages_data: List of page dicts containing 'raw_text' and 'page_number'.
            threshold_ratio: Fraction of pages where repetition triggers removal.
            min_occurrences: Minimum page count threshold.

        Returns:
            Set of normalized strings to strip from pages.
        """
        if not pages_data or len(pages_data) < 3:
            return set()

        line_counter = Counter()
        total_pages = len(pages_data)
        min_hits = max(min_occurrences, int(total_pages * threshold_ratio))

        for p in pages_data:
            raw = p.get("raw_text", "")
            lines = [l.strip() for l in raw.split("\n") if l.strip()]
            if not lines:
                continue

            # Check candidate header lines (first 3) and footer lines (last 3)
            candidates = set()
            for line in lines[:3]:
                if 4 <= len(line) <= 120:
                    candidates.add(line.lower())
            for line in lines[-3:]:
                if 4 <= len(line) <= 120:
                    candidates.add(line.lower())

            for cand in candidates:
                line_counter[cand] += 1

        repetitive = {
            line for line, count in line_counter.items()
            if count >= min_hits and not self.is_legitimate_prose(line)
        }

        logger.info(
            "Detected %d document-level repetitive header/footer patterns across %d pages",
            len(repetitive),
            total_pages,
        )
        return repetitive

    def is_legitimate_prose(self, line: str) -> bool:
        """Check if a line looks like substantial prose that should not be stripped.

        Args:
            line: Stripped lowercased line.

        Returns:
            True if legitimate prose, False if repetitive header/metadata artifact.
        """
        words = line.split()
        if len(words) > 12:
            return True
        # If it ends with punctuation indicating standard sentence
        if line.endswith((".", "?", "!")) and len(words) >= 6:
            return True
        return False

    def clean(self, raw_text: str, repetitive_patterns: Set[str] | None = None) -> str:
        """Apply all normalization steps to raw extracted PDF text.

        Args:
            raw_text: The raw text string.
            repetitive_patterns: Optional set of document-level repetitive strings to strip.

        Returns:
            A cleaned string with normalized whitespace and Unicode characters.
        """
        if not raw_text or not raw_text.strip():
            raise ValueError("Input text cannot be empty.")

        # Step 1: Unicode normalization (NFKD decomposes ligatures, etc.)
        text: str = unicodedata.normalize("NFKD", raw_text)

        # Step 2: Remove non-printable characters; preserve newlines and spaces
        text = "".join(ch for ch in text if ch.isprintable() or ch in "\n ")

        # Step 3: Fix hyphenated line breaks (e.g., "meth-\nod" -> "method")
        text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)

        # Step 4: Remove URLs and email addresses
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)
        text = re.sub(r"\b[\w.-]+@[\w.-]+\.\w+\b", " ", text)

        # Step 5: Remove academic citation brackets & author-year citations
        text = re.sub(r"\[\d+(?:\s*,\s*\d+|-|\s*;\s*\d+)*\]", " ", text)
        text = re.sub(r"\([A-Z][a-z]+(?:\s+et\s+al\.)?,\s*\d{4}[a-z]?\)", " ", text)

        # Step 6: Remove arXiv, ISBN, ISSN, DOI, copyright, and publisher headers
        text = re.sub(
            r"arXiv:\d+\.\d+(?:v\d+)?(?:\s*\[[\w.-]+\])?",
            " ",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(r"(?i)\bISBN(?:-1[03])?:?\s*[\d-]+\b", " ", text)
        text = re.sub(r"(?i)\bISSN:?\s*[\d-]+\b", " ", text)
        text = re.sub(r"(?i)\bdoi:\s*10\.\d{4,9}/\S+\b", " ", text)
        text = re.sub(r"(?i)copyright\s+©?\s*\d{4}\b.*", " ", text)
        text = re.sub(r"(?i)\bpage\s+\d+(\s+of\s+\d+)?\b", " ", text)

        # Step 7: Paragraph reconstruction & hyphenation repair
        text = self.reconstruct_paragraphs(text, repetitive_patterns=repetitive_patterns)

        # Step 8: Collapse three or more consecutive newlines to two
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Step 9: Collapse two or more consecutive spaces to one
        text = re.sub(r" {2,}", " ", text)

        # Step 10: Strip leading and trailing whitespace
        text = text.strip()

        return text

    def reconstruct_paragraphs(
        self, raw_text: str, repetitive_patterns: Set[str] | None = None
    ) -> str:
        """Reconstruct line-wrapped text into cohesive paragraphs before sentence segmentation.

        Repairs PDF line-wrap hyphenation while preserving genuine compounds,
        isolates headings and figure/table captions with double newlines, and joins
        wrapped prose lines that do not terminate in sentence punctuation.

        Args:
            raw_text: Raw or partially normalized text string.
            repetitive_patterns: Optional repetitive header/footer strings to strip.

        Returns:
            Text structured into paragraphs separated by double newlines.
        """
        lines = [l.strip() for l in raw_text.split("\n")]
        rep_set = {p.lower() for p in (repetitive_patterns or set())}

        heading_patterns = [
            r"(?i)^\s*(?:\d+[\.\s]*)?abstract\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?introduction\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?background\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?related\s+work\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?literature\s+review\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?methodology\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?methods\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?system\s+architecture\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?experiments?\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?results?\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?discussion\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?conclusions?\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?future\s+work\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?references\b",
            r"(?i)^\s*(?:\d+[\.\s]*)?acknowledg(?:e)?ments?\b",
        ]

        GENUINE_HYPHEN_PREFIXES = {
            "state", "real", "cross", "self", "multi", "end", "high",
            "low", "long", "short", "large", "fine", "pre", "post", "co"
        }

        paragraphs: List[str] = []
        curr_para = ""

        for line_str in lines:
            if not line_str:
                if curr_para:
                    paragraphs.append(curr_para)
                    curr_para = ""
                continue

            if line_str.lower() in rep_set or self.is_metadata_line(line_str):
                continue

            # Check if this line is an explicit section heading
            is_heading = False
            if 3 <= len(line_str) <= 75 and not line_str.endswith((".", "!", "?", ",", ";")):
                for pat in heading_patterns:
                    if re.search(pat, line_str):
                        is_heading = True
                        break

            # Check if line is a figure or table caption
            is_caption = bool(re.match(r"(?i)^(?:fig|figure|table)\s+\d+[:.]", line_str))

            if is_heading or is_caption:
                if curr_para:
                    paragraphs.append(curr_para)
                    curr_para = ""
                paragraphs.append(line_str)
                continue

            if not curr_para:
                curr_para = line_str
            else:
                # Check hyphenation at end of current paragraph line
                m_hyphen = re.search(r"(\w+)-$", curr_para)
                if m_hyphen:
                    prefix = m_hyphen.group(1).lower()
                    if prefix in GENUINE_HYPHEN_PREFIXES:
                        curr_para = curr_para + line_str
                    else:
                        # Strip trailing wrap hyphen and join
                        curr_para = curr_para[:-1] + line_str
                else:
                    # Regular wrapped line joining
                    curr_para = curr_para + " " + line_str

        if curr_para:
            paragraphs.append(curr_para)

        return "\n\n".join(paragraphs)

    def clean_pages(self, pages_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean all pages and heal page-boundary broken sentences.

        Args:
            pages_data: List of page dicts from PDFExtractor.

        Returns:
            Updated pages_data with 'clean_text' populated and page boundaries healed.
        """
        rep_patterns = self.detect_repetitive_headers_footers(pages_data)
        for p in pages_data:
            raw = p.get("raw_text", "")
            if not raw or not raw.strip():
                p["clean_text"] = ""
            else:
                p["clean_text"] = self.clean(raw, repetitive_patterns=rep_patterns)

        # Cross-page boundary healing:
        # If page N ends with incomplete clause (no terminal punctuation) and page N+1
        # begins with lowercase or continuation word, heal the flow in the combined document
        for i in range(len(pages_data) - 1):
            curr_clean = pages_data[i].get("clean_text", "").strip()
            next_clean = pages_data[i + 1].get("clean_text", "").strip()
            if not curr_clean or not next_clean:
                continue

            # Check if page ends abruptly without terminal punctuation
            if not curr_clean.endswith((".", "!", "?", '."', ".'", ')"', ".)")):
                first_word = next_clean.split()[0] if next_clean.split() else ""
                if first_word and (first_word[0].islower() or first_word.startswith((")", "]"))):
                    pages_data[i]["continues_to_next"] = True
                    pages_data[i + 1]["continues_from_prev"] = True

        return pages_data

    def is_metadata_line(self, line: str) -> bool:
        """Check if a single line is non-content metadata (publisher, ISBN, header/footer).

        Args:
            line: Stripped line text.

        Returns:
            True if line is non-content metadata, False if actual prose.
        """
        if not line:
            return True

        # ISBN / ISSN / DOI / Publisher / Copyright
        if re.search(
            r"(?i)\b(ISBN|ISSN|DOI|Publishing|Publisher|All rights reserved|Vol\.\s*\d+|Issue\s*\d+|pp\.\s*\d+-\d+)\b",
            line,
        ):
            return True

        # Pure author/affiliation line e.g., "Department of Computer Science..."
        if (
            re.search(
                r"(?i)\b(Department of|University of|Faculty of|School of|Institute of|College of)\b",
                line,
            )
            and len(line.split()) < 15
        ):
            return True

        # Page numbers e.g. "123", "Page 12 of 45"
        if re.match(r"^\d+$", line) or re.match(r"(?i)^page\s+\d+", line):
            return True

        # Pure citation/reference line e.g., "[1] Smith et al., 2020"
        if re.match(r"^\[\d+\]\s+[A-Z]", line) and len(line.split()) < 12:
            return True

        return False

    def strip_heading_prefix(self, sentence: str) -> Tuple[str, str | None]:
        """Strip section heading label prefixes (e.g., 'Abstract:', '1. Introduction —') from body sentences.

        Args:
            sentence: Raw candidate sentence.

        Returns:
            Tuple of (clean_body_sentence, detected_section_name_or_None)
        """
        s = sentence.strip()
        heading_patterns = [
            (r"(?i)^\s*(?:\d+[\.\s]*)?abstract\s*[:\.\-—–]\s*", "Abstract"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?introduction\s*[:\.\-—–]\s*", "Introduction"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?background\s*[:\.\-—–]\s*", "Background"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?related\s+work\s*[:\.\-—–]\s*", "Related Work"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?methodology\s*[:\.\-—–]\s*", "Methodology"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?methods\s*[:\.\-—–]\s*", "Methodology"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?experiments?\s*[:\.\-—–]\s*", "Experiments"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?results?\s*[:\.\-—–]\s*", "Results"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?discussion\s*[:\.\-—–]\s*", "Discussion"),
            (r"(?i)^\s*(?:\d+[\.\s]*)?conclusions?\s*[:\.\-—–]\s*", "Conclusion"),
            (r"(?i)^\s*(?:keywords?|index\s+terms?)\s*[:\.\-—–]\s*", "Keywords"),
        ]

        detected_sec = None
        for pat, sec_name in heading_patterns:
            match = re.match(pat, s)
            if match:
                detected_sec = sec_name
                s = s[match.end():].strip()
                break

        return s, detected_sec

    def is_content_sentence(self, sentence: str) -> bool:
        """Validate if a sentence contains meaningful semantic content for summarization.

        Filters out metadata, publisher text, citation fragments, headings,
        short noise, and sentences with high digit/symbol ratios or incomplete terminal punctuation.

        Args:
            sentence: Candidate summary sentence text.

        Returns:
            True if sentence is valid research content, False otherwise.
        """
        s = sentence.strip()
        if len(s) < 20 or len(s) > 650:
            return False

        words = s.split()
        if len(words) < 5:
            return False

        # Reject if sentence is metadata or publisher line
        if self.is_metadata_line(s):
            return False

        # Reject figure caption fragments e.g., "Figure 1: System overview."
        if re.match(r"(?i)^(fig|figure|table)\s+\d+[:.]", s) and len(words) < 12:
            return False

        # Reject reference / bibliography lines
        if (
            re.match(r"^(?:\d+\.|\|\s*\d+|\[\d+\])", s)
            and re.search(r"\b(19|20)\d{2}\b", s)
            and len(words) < 15
        ):
            return False

        # Reject header / footer patterns
        if (
            re.search(
                r"(?i)\b(journal of|proceedings of|conference on|volume\s+\d+|issue\s+\d+|pages?\s+\d+)\b",
                s,
            )
            and len(words) < 14
        ):
            return False

        # Strict sentence integrity validation
        is_valid, score, _ = sentence_validator.validate_sentence(s)
        if not is_valid or score < 0.70:
            return False

        return True
