"""Important Findings & Result Metrics Extractor module — Phase 6.

Extracts top 10-20 key research findings, problem statements, research objectives,
and quantitative metrics from paper text with full source traceability.

Rule C-01: Pure NLP module. 100% Extractive.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

import re
import time
from typing import List, Tuple

from app.models.structure import FindingItem, ResultMetric
from app.nlp.cleaner import TextCleaner

# Indicator phrases for finding categories
FINDING_INDICATORS = {
    "Problem Statement": [
        "problem",
        "challenge",
        "limitation of prior",
        "drawback",
        "issue",
        "bottleneck",
        "suffers from",
    ],
    "Research Objective": [
        "objective",
        "goal",
        "aim to",
        "aims to",
        "purpose of this paper",
        "in this work, we propose",
    ],
    "Proposed Solution": [
        "we propose",
        "we introduce",
        "our method",
        "our approach",
        "our framework",
        "this paper presents",
    ],
    "Key Finding": [
        "we find that",
        "results show that",
        "demonstrates that",
        "outperforms",
        "achieves state-of-the-art",
        "significantly improves",
        "observed that",
        "leads to a reduction",
        "increases accuracy",
    ],
}

# Patterns for extracting quantitative metrics (e.g. "96.4% accuracy", "12 ms latency", "F1 score of 0.88")
METRIC_PATTERNS = [
    (r"(?i)(\baccuracy\b[^\.\;\n]{0,30}\b\d+(?:\.\d+)?\s*%)", "Accuracy"),
    (
        r"(?i)(\bf1(?:-score)?\b[^\.\;\n]{0,30}\b0?\.\d+|\b\d+(?:\.\d+)?\s*%\b\s*f1)",
        "F1-Score",
    ),
    (r"(?i)(\bprecision\b[^\.\;\n]{0,30}\b\d+(?:\.\d+)?\s*%)", "Precision"),
    (r"(?i)(\brecall\b[^\.\;\n]{0,30}\b\d+(?:\.\d+)?\s*%)", "Recall"),
    (
        r"(?i)(\blatency|processing time|speedup\b[^\.\;\n]{0,30}\b\d+(?:\.\d+)?\s*(?:ms|seconds|min|x)\b)",
        "Latency / Speed",
    ),
    (
        r"(?i)(\bdataset|samples|instances\b[^\.\;\n]{0,30}\b\d+(?:,\d+)*\b)",
        "Dataset Scale",
    ),
]


class ImportantFindingsAnalyzer:
    """Extracts top 10-20 key findings and quantitative experimental metrics."""

    def __init__(self) -> None:
        """Initialize cleaner."""
        self.cleaner = TextCleaner()

    def analyze_findings(
        self, text: str, page_count: int = 1
    ) -> Tuple[List[FindingItem], List[ResultMetric]]:
        """Extract key findings and experimental metrics with source traceability.

        Args:
            text: Cleaned paper text.
            page_count: Estimated total pages.

        Returns:
            Tuple of (FindingItem list, ResultMetric list).
        """
        if not text or not text.strip():
            return [], []

        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
        findings: List[FindingItem] = []
        metrics: List[ResultMetric] = []
        seen_sentences = set()

        curr_section = "Results & Findings"

        for idx, sentence in enumerate(sentences):
            # Check section heading
            s_lower = sentence.lower()
            if re.search(
                r"(?i)^\d*[\.\s]*(introduction|methodology|experiments|results|conclusion)",
                s_lower,
            ):
                curr_section = sentence[:40]

            if not self.cleaner.is_content_sentence(sentence):
                continue

            est_page = max(
                1, min(page_count, int((idx / max(1, len(sentences))) * page_count) + 1)
            )

            # Step 1: Category indicators
            matched_category = None
            for category, keywords in FINDING_INDICATORS.items():
                if any(kw in s_lower for kw in keywords):
                    matched_category = category
                    break

            if matched_category and sentence.lower() not in seen_sentences:
                seen_sentences.add(sentence.lower())
                finding_id = f"find_{len(findings) + 1}"
                score = 0.95 if matched_category == "Key Finding" else 0.85
                findings.append(
                    FindingItem(
                        finding_id=finding_id,
                        sentence_text=sentence,
                        category=matched_category,
                        source_page=est_page,
                        source_section=curr_section,
                        importance_score=score,
                    )
                )

            # Step 2: Quantitative Metrics Extraction
            for pattern, metric_type in METRIC_PATTERNS:
                match = re.search(pattern, sentence)
                if match:
                    metric_str = match.group(1).strip()
                    metrics.append(
                        ResultMetric(
                            metric_name=metric_type,
                            metric_value=metric_str,
                            sentence_text=sentence,
                            source_page=est_page,
                            source_section=curr_section,
                        )
                    )
                    break  # 1 metric per sentence

            if len(findings) >= 20 and len(metrics) >= 15:
                break

        # Deduplicate metrics by value
        unique_metrics: List[ResultMetric] = []
        seen_vals = set()
        for m in metrics:
            if m.metric_value.lower() not in seen_vals:
                seen_vals.add(m.metric_value.lower())
                unique_metrics.append(m)

        return findings[:20], unique_metrics[:15]
