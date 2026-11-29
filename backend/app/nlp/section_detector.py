"""Section Detector module — Phase 3 & Full Document Structure Intelligence.

Detects all academic paper sections (Abstract, Introduction, Background, Related Work,
Methodology, Architecture, System Design, Dataset, Experiments, Results, Discussion,
Findings, Conclusion, Limitations, Future Work, References, Appendix) using layout,
numbering, and regex heading patterns.
"""

import re
from typing import Any, Dict, List, Tuple

SECTION_NAMES = [
    "Abstract",
    "Introduction",
    "Background",
    "Related Work",
    "Literature Review",
    "Methodology",
    "Methods",
    "Proposed Method",
    "Architecture",
    "System Design",
    "Framework",
    "Implementation",
    "Dataset",
    "Experimental Setup",
    "Experiments",
    "Results",
    "Evaluation",
    "Discussion",
    "Findings",
    "Conclusion",
    "Conclusions",
    "Limitations",
    "Future Work",
    "References",
    "Acknowledgements",
    "Appendix",
]

# Regex patterns for matching standard academic headings
PATTERNS: Dict[str, str] = {
    "Abstract": r"(?i)^\s*(?:\d+[\.\s]*)?abstract\b",
    "Introduction": r"(?i)^\s*(?:\d+[\.\s]*)?introduction\b",
    "Background": r"(?i)^\s*(?:\d+[\.\s]*)?background\b",
    "Related Work": r"(?i)^\s*(?:\d+[\.\s]*)?(?:related\s+work|prior\s+work)\b",
    "Literature Review": r"(?i)^\s*(?:\d+[\.\s]*)?literature\s+review\b",
    "Methodology": r"(?i)^\s*(?:\d+[\.\s]*)?(?:methodology|methods|experimental\s+procedures)\b",
    "Methods": r"(?i)^\s*(?:\d+[\.\s]*)?methods\b",
    "Proposed Method": r"(?i)^\s*(?:\d+[\.\s]*)?(?:proposed\s+(?:method|model|approach|framework|system))\b",
    "Architecture": r"(?i)^\s*(?:\d+[\.\s]*)?(?:architecture|model\s+architecture|network\s+architecture)\b",
    "System Design": r"(?i)^\s*(?:\d+[\.\s]*)?system\s+design\b",
    "Framework": r"(?i)^\s*(?:\d+[\.\s]*)?(?:framework|conceptual\s+framework)\b",
    "Implementation": r"(?i)^\s*(?:\d+[\.\s]*)?implementation(?:\s+details)?\b",
    "Dataset": r"(?i)^\s*(?:\d+[\.\s]*)?(?:datasets?|benchmark\s+data|corpus)\b",
    "Experimental Setup": r"(?i)^\s*(?:\d+[\.\s]*)?experimental\s+(?:setup|setting|environment)\b",
    "Experiments": r"(?i)^\s*(?:\d+[\.\s]*)?experiments?\b",
    "Results": r"(?i)^\s*(?:\d+[\.\s]*)?(?:results|experimental\s+results)\b",
    "Evaluation": r"(?i)^\s*(?:\d+[\.\s]*)?(?:evaluation|performance\s+evaluation)\b",
    "Discussion": r"(?i)^\s*(?:\d+[\.\s]*)?discussion\b",
    "Findings": r"(?i)^\s*(?:\d+[\.\s]*)?(?:findings|key\s+findings)\b",
    "Conclusion": r"(?i)^\s*(?:\d+[\.\s]*)?(?:conclusion|conclusions|concluding\s+remarks)\b",
    "Conclusions": r"(?i)^\s*(?:\d+[\.\s]*)?conclusions\b",
    "Limitations": r"(?i)^\s*(?:\d+[\.\s]*)?limitations?(?:\s+and\s+future\s+work)?\b",
    "Future Work": r"(?i)^\s*(?:\d+[\.\s]*)?future\s+(?:work|directions?|scope)\b",
    "References": r"(?i)^\s*(?:\d+[\.\s]*)?(?:references|bibliography)\b",
    "Acknowledgements": r"(?i)^\s*(?:\d+[\.\s]*)?acknowledg(?:e)?ments?\b",
    "Appendix": r"(?i)^\s*(?:\d+[\.\s]*)?appendix\b",
}


class SectionDetector:
    """Detects academic paper sections based on headings and page positions."""

    def detect_sections(self, text: str) -> Dict[str, str]:
        """Detect and slice text into named sections by headings.

        Args:
            text: Clean or raw text of the paper.

        Returns:
            Dictionary mapping section name to section text.
        """
        sections: Dict[str, str] = {}
        if not text or not text.strip():
            return sections

        lines = text.split("\n")
        heading_matches: List[Tuple[int, str]] = []

        for idx, line in enumerate(lines):
            line_str = line.strip()
            if not line_str or len(line_str) > 70:  # Headings are short lines
                continue
            for sec_name, pattern in PATTERNS.items():
                if re.search(pattern, line_str):
                    heading_matches.append((idx, sec_name))
                    break

        if not heading_matches:
            # Fallback: assign first portion to Introduction or Abstract
            sections["Introduction"] = text[:1500]
            return sections

        # Sort matches by line index
        heading_matches.sort(key=lambda x: x[0])

        for i in range(len(heading_matches)):
            start_line, sec_name = heading_matches[i]
            end_line = (
                heading_matches[i + 1][0]
                if i + 1 < len(heading_matches)
                else len(lines)
            )
            sec_text = "\n".join(lines[start_line + 1 : end_line]).strip()
            sections[sec_name] = sec_text if sec_text else lines[start_line].strip()

        return sections

    def detect_sections_from_pages(
        self, pages_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Detect sections across page records, tracking exact page ranges.

        Args:
            pages_data: List of page dicts.

        Returns:
            List of section records with title, category, start_page, end_page, text.
        """
        detected: List[Dict[str, Any]] = []
        current_sec = "Introduction"
        current_text: List[str] = []
        start_page = 1

        for p in pages_data:
            page_num = p.get("page_number", 1)
            raw = p.get("clean_text") or p.get("raw_text") or ""
            lines = raw.split("\n")

            for line in lines:
                line_str = line.strip()
                if not line_str or len(line_str) > 70:
                    current_text.append(line)
                    continue

                matched = None
                for sec_name, pattern in PATTERNS.items():
                    if re.search(pattern, line_str):
                        matched = sec_name
                        break

                if matched and matched != current_sec:
                    if current_text:
                        detected.append(
                            {
                                "title": current_sec,
                                "category": current_sec,
                                "start_page": start_page,
                                "end_page": page_num,
                                "text": "\n".join(current_text).strip(),
                            }
                        )
                    current_sec = matched
                    current_text = [line]
                    start_page = page_num
                else:
                    current_text.append(line)

        if current_text:
            detected.append(
                {
                    "title": current_sec,
                    "category": current_sec,
                    "start_page": start_page,
                    "end_page": pages_data[-1].get("page_number", start_page) if pages_data else start_page,
                    "text": "\n".join(current_text).strip(),
                }
            )

        return detected
