"""Document Structure Parser module — Phase 6.

Parses cleaned paper text into a hierarchical Document Structure tree
(Abstract, Introduction, Related Work, Methodology, Experiments, Results, Conclusion).

Rule C-01: Pure NLP module.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

import re
import time
from typing import List, Tuple

from app.models.structure import SectionNode

# Canonical section pattern matchers
SECTION_PATTERNS = [
    ("Abstract", r"(?i)^(?:\d+[\.\s]+)?abstract\b"),
    ("Introduction", r"(?i)^(?:\d+[\.\s]+)?(?:introduction|background|overview)\b"),
    ("Related Work", r"(?i)^(?:\d+[\.\s]+)?(?:related\s+work|literature\s+review)\b"),
    (
        "Methodology",
        r"(?i)^(?:\d+[\.\s]+)?(?:methodology|methods|proposed\s+method|architecture|framework)\b",
    ),
    (
        "Experiments",
        r"(?i)^(?:\d+[\.\s]+)?(?:experiments|experimental\s+setup|dataset|datasets)\b",
    ),
    ("Results", r"(?i)^(?:\d+[\.\s]+)?(?:results|evaluation|findings)\b"),
    ("Discussion", r"(?i)^(?:\d+[\.\s]+)?discussion\b"),
    (
        "Conclusion",
        r"(?i)^(?:\d+[\.\s]+)?(?:conclusion|conclusions|concluding\s+remarks)\b",
    ),
]


class DocumentStructureParser:
    """Parses text into a hierarchical tree of SectionNode objects."""

    def parse_structure(self, text: str, page_count: int = 1) -> List[SectionNode]:
        """Build hierarchical SectionNode tree from paper text.

        Args:
            text: Cleaned full paper text.
            page_count: Estimated document pages.

        Returns:
            List of top-level SectionNode objects.
        """
        if not text or not text.strip():
            return []

        lines = text.split("\n")
        total_chars = len(text)
        char_offset = 0

        headings: List[Tuple[int, str, str, int]] = (
            []
        )  # (line_idx, heading_title, category, char_offset)
        seen_categories = set()

        for line_idx, line in enumerate(lines):
            l_str = line.strip()
            if 3 <= len(l_str) <= 100:
                for category, pattern in SECTION_PATTERNS:
                    if re.search(pattern, l_str):
                        if (
                            category not in seen_categories
                            or "method" in category.lower()
                        ):
                            headings.append((line_idx, l_str, category, char_offset))
                            seen_categories.add(category)
                        break
            char_offset += len(line) + 1

        if not headings:
            # Fallback single node if no explicit headings matched
            excerpt = text[:300] + "..." if len(text) > 300 else text
            return [
                SectionNode(
                    section_id="sec_1",
                    title="Full Document",
                    section_category="General",
                    level=1,
                    page_number=1,
                    word_count=len(text.split()),
                    content_excerpt=excerpt,
                    children=[],
                )
            ]

        nodes: List[SectionNode] = []

        for i, (line_idx, heading_title, category, sec_off) in enumerate(headings):
            next_line_idx = headings[i + 1][0] if i + 1 < len(headings) else len(lines)
            section_body = "\n".join(lines[line_idx + 1 : next_line_idx]).strip()

            words = section_body.split()
            word_count = len(words)
            excerpt = " ".join(words[:50]) + "..." if word_count > 50 else section_body

            page_num = max(
                1,
                min(page_count, int((sec_off / max(1, total_chars)) * page_count) + 1),
            )
            sec_id = f"sec_{i + 1}"

            # Subsection detection (lines starting with 1.1, 2.3, etc.)
            children: List[SectionNode] = []
            sub_lines = section_body.split("\n")
            for sub_idx, sub_line in enumerate(sub_lines):
                sub_str = sub_line.strip()
                if re.match(r"^\d+\.\d+\s+[A-Z]", sub_str) and len(sub_str) < 80:
                    child_excerpt = (
                        sub_lines[sub_idx + 1] if sub_idx + 1 < len(sub_lines) else ""
                    )
                    children.append(
                        SectionNode(
                            section_id=f"{sec_id}_sub_{len(children) + 1}",
                            title=sub_str,
                            section_category=category,
                            level=2,
                            page_number=page_num,
                            word_count=len(sub_str.split()),
                            content_excerpt=child_excerpt[:200],
                            children=[],
                        )
                    )

            nodes.append(
                SectionNode(
                    section_id=sec_id,
                    title=heading_title,
                    section_category=category,
                    level=1,
                    page_number=page_num,
                    word_count=word_count,
                    content_excerpt=excerpt,
                    children=children,
                )
            )

        return nodes
