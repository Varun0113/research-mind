"""Architecture Analyzer NLP module — Phase 6 Enterprise Enhancement.

Detects architecture, system design, methodology, pipeline, framework, workflow,
and novel contribution sections in research papers.

Rule C-01: One module, one NLP responsibility.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

import re
import time
from typing import Dict, List, Optional, Tuple

from app.models.architecture import ArchitectureAnalysis, ArchitectureSection

# ---------------------------------------------------------------------------
# Section heading patterns (priority-ordered)
# ---------------------------------------------------------------------------
ARCHITECTURE_PATTERNS: Dict[str, List[str]] = {
    "System Architecture": [
        r"(?i)\bsystem\s+architecture\b",
        r"(?i)\barchitecture\s+overview\b",
        r"(?i)\barchitectural\s+design\b",
        r"(?i)\bsystem\s+design\b",
    ],
    "Architecture": [
        r"(?i)^(?:\d+[\.\s]+)?architecture\b",
        r"(?i)\bproposed\s+architecture\b",
        r"(?i)\bmodel\s+architecture\b",
    ],
    "Proposed System": [
        r"(?i)\bproposed\s+(?:system|model|approach|framework|method)\b",
        r"(?i)\bproposed\s+design\b",
    ],
    "Framework": [
        r"(?i)^(?:\d+[\.\s]+)?(?:framework|system\s+framework)\b",
        r"(?i)\blearning\s+framework\b",
        r"(?i)\bexperimental\s+framework\b",
    ],
    "Methodology": [
        r"(?i)^(?:\d+[\.\s]+)?(?:methodology|methods|method|experimental\s+setup)\b",
        r"(?i)\bresearch\s+methodology\b",
        r"(?i)\bproposed\s+methodology\b",
    ],
    "Pipeline": [
        r"(?i)^(?:\d+[\.\s]+)?pipeline\b",
        r"(?i)\bprocessing\s+pipeline\b",
        r"(?i)\bdata\s+pipeline\b",
        r"(?i)\bmodel\s+pipeline\b",
    ],
    "Workflow": [
        r"(?i)^(?:\d+[\.\s]+)?workflow\b",
        r"(?i)\bsystem\s+workflow\b",
        r"(?i)\bexperimental\s+workflow\b",
    ],
    "Model Overview": [
        r"(?i)\bmodel\s+overview\b",
        r"(?i)\bnetwork\s+architecture\b",
        r"(?i)\bneural\s+network\s+design\b",
        r"(?i)\bmodel\s+description\b",
    ],
    "Implementation": [
        r"(?i)^(?:\d+[\.\s]+)?implementation\b",
        r"(?i)\bimplementation\s+details\b",
        r"(?i)\bsystem\s+implementation\b",
    ],
    "Approach": [
        r"(?i)^(?:\d+[\.\s]+)?(?:approach|our\s+approach)\b",
        r"(?i)\bproposed\s+approach\b",
    ],
    "Design": [
        r"(?i)^(?:\d+[\.\s]+)?(?:design|system\s+design|module\s+design)\b",
    ],
    "Key Findings": [
        r"(?i)^(?:\d+[\.\s]+)?(?:key\s+findings|findings)\b",
        r"(?i)\bmain\s+findings\b",
    ],
    "Novelty": [
        r"(?i)\bnovelty\b",
        r"(?i)\bnovel\s+(?:contribution|approach|technique|method)\b",
        r"(?i)\binnovation\b",
    ],
    "Contribution": [
        r"(?i)^(?:\d+[\.\s]+)?(?:contribution|contributions|our\s+contribution)\b",
        r"(?i)\bkey\s+contribution\b",
        r"(?i)\bmain\s+contribution\b",
        r"(?i)\bpaper\s+contribution\b",
    ],
}

# Block diagram / figure description indicators
DIAGRAM_KEYWORDS = [
    "figure",
    "fig.",
    "block diagram",
    "flow chart",
    "flowchart",
    "data flow",
    "system flow",
    "architecture diagram",
    "overview diagram",
    "schematic",
    "module",
    "component",
    "layer",
    "encoder",
    "decoder",
    "transformer",
    "attention",
    "embedding",
    "backbone",
]


class ArchitectureAnalyzer:
    """Detects and extracts architecture, methodology, and contribution sections."""

    def _match_section(self, line: str) -> Optional[Tuple[str, float]]:
        """Match a text line against all architecture section patterns.

        Args:
            line: Single text line to test.

        Returns:
            Tuple of (section_name, confidence) if matched, else None.
        """
        line_stripped = line.strip()
        if not line_stripped or len(line_stripped) > 150:
            return None

        for section_name, patterns in ARCHITECTURE_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, line_stripped):
                    # Base confidence from heading length heuristic (shorter = more heading-like)
                    word_count = len(line_stripped.split())
                    if word_count <= 5:
                        confidence = 0.90
                    elif word_count <= 10:
                        confidence = 0.75
                    else:
                        confidence = 0.55
                    return (section_name, confidence)

        return None

    def _detect_diagram_paragraphs(self, text: str) -> List[str]:
        """Find paragraphs that describe block diagrams, figures or system flows.

        Args:
            text: Full paper text.

        Returns:
            List of diagram-describing paragraph snippets.
        """
        paragraphs = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
        diagram_paras = []
        for para in paragraphs:
            lower_para = para.lower()
            matches = sum(1 for kw in DIAGRAM_KEYWORDS if kw in lower_para)
            if matches >= 2 and len(para.split()) >= 15:
                diagram_paras.append(para[:500])
        return diagram_paras[:5]

    def _estimate_page_number(
        self, char_offset: int, total_chars: int, page_count: int
    ) -> int:
        """Estimate page number from character offset ratio.

        Args:
            char_offset: Character position in full text.
            total_chars: Total characters in document.
            page_count: Total pages in document.

        Returns:
            Estimated 1-indexed page number.
        """
        if total_chars <= 0 or page_count <= 0:
            return 1
        ratio = char_offset / total_chars
        return max(1, min(page_count, int(ratio * page_count) + 1))

    def analyze(self, text: str, page_count: int = 1) -> ArchitectureAnalysis:
        """Analyze paper text to detect architecture and contribution sections.

        Args:
            text: Full cleaned paper text.
            page_count: Number of pages in the document.

        Returns:
            ArchitectureAnalysis containing all detected sections.
        """
        start_time = time.time()

        sections: List[ArchitectureSection] = []
        seen_section_names: set = set()

        if not text or not text.strip():
            return ArchitectureAnalysis(
                sections=[],
                has_architecture=False,
                diagram_descriptions=[],
                processing_time_ms=0,
            )

        lines = text.split("\n")
        total_chars = len(text)
        char_offset = 0

        # Pass 1: scan line-by-line for heading matches
        heading_positions: List[Tuple[int, str, float, int]] = (
            []
        )  # (line_idx, section, conf, char_off)

        for line_idx, line in enumerate(lines):
            result = self._match_section(line)
            if result:
                section_name, confidence = result
                if section_name not in seen_section_names:
                    seen_section_names.add(section_name)
                    heading_positions.append(
                        (line_idx, section_name, confidence, char_offset)
                    )
            char_offset += len(line) + 1  # +1 for newline

        # Pass 2: extract paragraphs for each heading
        for i, (line_idx, section_name, confidence, sec_char_off) in enumerate(
            heading_positions
        ):
            # Determine end of section
            if i + 1 < len(heading_positions):
                end_line = heading_positions[i + 1][0]
            else:
                end_line = min(line_idx + 60, len(lines))

            # Extract 3–5 sentences of content after heading
            content_lines = lines[line_idx + 1 : end_line]
            paragraph = " ".join(l.strip() for l in content_lines if l.strip())
            paragraph = paragraph[:800]  # cap at 800 chars

            page_num = self._estimate_page_number(sec_char_off, total_chars, page_count)

            sections.append(
                ArchitectureSection(
                    title=lines[line_idx].strip(),
                    section=section_name,
                    page_number=page_num,
                    paragraph=paragraph,
                    confidence=confidence,
                )
            )

        # Pass 3: detect diagram-describing paragraphs
        diagram_descriptions = self._detect_diagram_paragraphs(text)

        processing_time_ms = int((time.time() - start_time) * 1000)

        return ArchitectureAnalysis(
            sections=sections,
            has_architecture=len(sections) > 0,
            diagram_descriptions=diagram_descriptions,
            processing_time_ms=processing_time_ms,
        )
