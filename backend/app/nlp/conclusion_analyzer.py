"""Conclusion Analyzer NLP module — Phase 6 Enterprise Enhancement.

Detects conclusion, future work, limitations, research contribution, and key
takeaway sections in research papers. Extracts structured insights.

Rule C-01: One module, one NLP responsibility.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

import re
import time
from collections import Counter
from typing import Dict, List, Optional, Tuple

from app.models.conclusion import ConclusionAnalysis, ConclusionSection

# ---------------------------------------------------------------------------
# Heading patterns for conclusion-related sections
# ---------------------------------------------------------------------------
CONCLUSION_PATTERNS: Dict[str, List[str]] = {
    "Conclusion": [
        r"(?i)^(?:\d+[\.\s]+)?conclusion[s]?\b",
        r"(?i)^(?:\d+[\.\s]+)?concluding\s+remarks?\b",
        r"(?i)^(?:\d+[\.\s]+)?summary\s+and\s+conclusion\b",
        r"(?i)^(?:\d+[\.\s]+)?final\s+remarks?\b",
        r"(?i)^(?:\d+[\.\s]+)?closing\s+remarks?\b",
    ],
    "Future Work": [
        r"(?i)^(?:\d+[\.\s]+)?future\s+(?:work|research|directions?|scope)\b",
        r"(?i)^(?:\d+[\.\s]+)?open\s+problems?\b",
        r"(?i)^(?:\d+[\.\s]+)?directions?\s+for\s+future\b",
        r"(?i)\bfuture\s+research\s+directions?\b",
    ],
    "Limitations": [
        r"(?i)^(?:\d+[\.\s]+)?limitations?\b",
        r"(?i)^(?:\d+[\.\s]+)?constraints?\b",
        r"(?i)\bstudy\s+limitations?\b",
        r"(?i)\bresearch\s+limitations?\b",
    ],
    "Discussion": [
        r"(?i)^(?:\d+[\.\s]+)?discussion\b",
        r"(?i)^(?:\d+[\.\s]+)?discussion\s+and\s+analysis\b",
        r"(?i)^(?:\d+[\.\s]+)?analysis\s+and\s+discussion\b",
    ],
    "Results": [
        r"(?i)^(?:\d+[\.\s]+)?(?:results|experimental\s+results|evaluation\s+results)\b",
        r"(?i)^(?:\d+[\.\s]+)?(?:findings|key\s+findings)\b",
        r"(?i)^(?:\d+[\.\s]+)?performance\s+(?:evaluation|analysis)\b",
    ],
    "Summary": [
        r"(?i)^(?:\d+[\.\s]+)?summary\b",
        r"(?i)^(?:\d+[\.\s]+)?executive\s+summary\b",
        r"(?i)^(?:\d+[\.\s]+)?paper\s+summary\b",
    ],
}

# Phrases indicating a key takeaway sentence
TAKEAWAY_INDICATORS = [
    r"\bwe\s+(?:show|demonstrate|prove|propose|present|achieve|find|conclude)\b",
    r"\bour\s+(?:model|method|approach|system|results?|framework|analysis)\b",
    r"\bthe\s+(?:results?|experiments?|evaluation)\s+(?:show|demonstrate|confirm|validate|indicate)\b",
    r"\bthis\s+(?:paper|work|study)\s+(?:presents?|proposes?|introduces?|demonstrates?)\b",
    r"\bin\s+(?:summary|conclusion|this\s+paper)\b",
    r"\bexperiments?\s+(?:show|demonstrate|confirm|prove)\b",
    r"\bsignificant(?:ly)?\s+(?:better|improve|outperform|reduce|increase)\b",
    r"\bstate.of.the.art\b",
    r"\bsuperior\s+performance\b",
    r"\bachiev(?:e|ed|ing)\s+(?:higher|better|significant)\b",
]

# Common conclusion filler words for keyword extraction filtering
CONCLUSION_STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "but",
    "in",
    "on",
    "at",
    "to",
    "for",
    "of",
    "with",
    "by",
    "from",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "have",
    "has",
    "had",
    "do",
    "does",
    "did",
    "will",
    "would",
    "could",
    "should",
    "may",
    "might",
    "shall",
    "this",
    "that",
    "these",
    "those",
    "it",
    "its",
    "we",
    "our",
    "they",
    "their",
    "also",
    "as",
    "so",
    "not",
    "can",
    "more",
    "such",
    "which",
    "however",
    "therefore",
    "thus",
    "furthermore",
    "moreover",
    "additionally",
    "paper",
    "work",
    "study",
    "approach",
    "method",
    "model",
    "system",
    "results",
    "show",
}


class ConclusionAnalyzer:
    """Detects and extracts conclusion, future work, limitations, and takeaways."""

    def _match_section_heading(self, line: str) -> Optional[str]:
        """Match a line against conclusion-related section headings.

        Args:
            line: Single text line.

        Returns:
            Matched section key or None.
        """
        stripped = line.strip()
        if not stripped or len(stripped) > 120:
            return None
        for section_key, patterns in CONCLUSION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, stripped):
                    return section_key
        return None

    def _extract_takeaways(self, text: str, max_takeaways: int = 10) -> List[str]:
        """Extract key takeaway sentences from conclusion text.

        Args:
            text: Conclusion or full paper text.
            max_takeaways: Maximum number of takeaways to return.

        Returns:
            List of key takeaway sentence strings.
        """
        # Sentence tokenize with simple regex
        sentences = re.split(r"(?<=[.!?])\s+", text)
        scored: List[Tuple[float, str]] = []

        for sentence in sentences:
            sent = sentence.strip()
            if len(sent) < 30 or len(sent) > 600:
                continue
            score = 0.0
            for indicator in TAKEAWAY_INDICATORS:
                if re.search(indicator, sent, re.IGNORECASE):
                    score += 1.0
            if score > 0:
                scored.append((score, sent))

        # Sort by score descending
        scored.sort(key=lambda x: x[0], reverse=True)
        return [sent for _, sent in scored[:max_takeaways]]

    def _extract_conclusion_keywords(self, text: str, top_n: int = 15) -> List[str]:
        """Extract top keywords from conclusion text using term frequency.

        Args:
            text: Conclusion section text.
            top_n: Number of keywords to return.

        Returns:
            List of top keyword strings.
        """
        tokens = re.findall(r"\b[a-zA-Z]{4,}\b", text.lower())
        filtered = [t for t in tokens if t not in CONCLUSION_STOPWORDS]
        freq = Counter(filtered)
        return [word for word, _ in freq.most_common(top_n)]

    def _extract_research_contribution(self, text: str) -> str:
        """Extract a brief research contribution statement from paper text.

        Args:
            text: Full or conclusion paper text.

        Returns:
            Contribution summary string (up to 3 sentences).
        """
        contribution_patterns = [
            r"(?i)(?:this paper|this work|this study|we)\s+(?:present|propose|introduce|develop|show|demonstrate)[^.!?]*[.!?]",
            r"(?i)(?:our|the)\s+(?:main|key|primary|principal)\s+contribution[^.!?]*[.!?]",
            r"(?i)the\s+(?:proposed|presented|novel)\s+(?:method|approach|model|system|framework)[^.!?]*[.!?]",
        ]
        contributions = []
        for pattern in contribution_patterns:
            matches = re.findall(pattern, text[:5000])
            contributions.extend(matches[:2])
        if not contributions:
            # Fallback: first 2 sentences of conclusion section
            sentences = re.split(r"(?<=[.!?])\s+", text[:1000])
            contributions = [s.strip() for s in sentences[:2] if len(s.strip()) > 30]

        return " ".join(contributions[:3]).strip()

    def _detect_sections_by_heading(self, text: str) -> Dict[str, str]:
        """Split text into named conclusion-related sections.

        Args:
            text: Full paper text.

        Returns:
            Dict mapping section key to section text.
        """
        sections: Dict[str, str] = {k: "" for k in CONCLUSION_PATTERNS}
        lines = text.split("\n")
        heading_positions: List[Tuple[int, str]] = []

        for idx, line in enumerate(lines):
            match = self._match_section_heading(line)
            if match and match not in [h[1] for h in heading_positions]:
                heading_positions.append((idx, match))

        for i, (line_idx, section_key) in enumerate(heading_positions):
            end_line = (
                heading_positions[i + 1][0]
                if i + 1 < len(heading_positions)
                else min(line_idx + 80, len(lines))
            )
            content = "\n".join(lines[line_idx + 1 : end_line]).strip()
            sections[section_key] = content[:2000]

        return sections

    def analyze(self, text: str, page_count: int = 1) -> ConclusionAnalysis:
        """Analyze paper text to extract conclusion, takeaways, and key insights.

        Args:
            text: Full cleaned paper text.
            page_count: Total pages in document.

        Returns:
            ConclusionAnalysis with all extracted conclusion insights.
        """
        start_time = time.time()

        if not text or not text.strip():
            return ConclusionAnalysis(
                conclusion="",
                future_scope="",
                limitations="",
                research_contribution="",
                main_takeaways=[],
                top_key_points=[],
                keywords_from_conclusion=[],
                has_conclusion=False,
                detected_sections=[],
                processing_time_ms=0,
            )

        # Detect section texts
        section_texts = self._detect_sections_by_heading(text)

        conclusion_text = section_texts.get("Conclusion", "")
        future_text = section_texts.get("Future Work", "")
        limitations_text = section_texts.get("Limitations", "")

        # Build source text for takeaway extraction (conclusion + discussion)
        takeaway_source = (
            conclusion_text
            + " "
            + section_texts.get("Discussion", "")
            + " "
            + section_texts.get("Results", "")
        )

        # Extract components
        takeaways = self._extract_takeaways(takeaway_source, max_takeaways=10)
        top_key_points = self._extract_takeaways(text, max_takeaways=10)
        contribution = self._extract_research_contribution(
            conclusion_text or text[:3000]
        )

        # Conclusion keywords
        kw_source = conclusion_text if conclusion_text else text[-3000:]
        conclusion_keywords = self._extract_conclusion_keywords(kw_source, top_n=15)

        # Build detected sections list
        detected_sections = [
            ConclusionSection(
                section_key=key,
                content=content,
                word_count=len(content.split()),
            )
            for key, content in section_texts.items()
            if content.strip()
        ]

        has_conclusion = bool(conclusion_text or takeaways)

        processing_time_ms = int((time.time() - start_time) * 1000)

        return ConclusionAnalysis(
            conclusion=conclusion_text[:1500] if conclusion_text else "",
            future_scope=future_text[:800] if future_text else "",
            limitations=limitations_text[:800] if limitations_text else "",
            research_contribution=contribution,
            main_takeaways=takeaways,
            top_key_points=top_key_points,
            keywords_from_conclusion=conclusion_keywords,
            has_conclusion=has_conclusion,
            detected_sections=detected_sections,
            processing_time_ms=processing_time_ms,
        )
