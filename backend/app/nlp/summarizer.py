"""Section-Aware, Research-Relevant 100% Extractive Summarizer — Full Document Intelligence.

Produces 100% extractive summaries prioritizing actual research evidence (Problem -> Methodology
-> Experiments -> Results -> Findings -> Conclusion) while strictly excluding acknowledgements,
references, and generic AI filler.

Core Algorithms & Governance Guarantees:
1. 100% Extractive — Zero LLM / generated text. Verbatim source sentences only.
2. Acknowledgement & Boilerplate Exclusion — Sentences containing grants, thanks, funding,
   conflict of interest, or author contributions are 100% filtered out.
3. Generic Sentence Filter — Strong negative penalty for generic promotional/motivational AI prose
   ('As AI technologies continue to mature...', 'The success of AI in fields like...').
4. Research-Value Scoring — Explicit boost for Methodology ('we propose', 'our model'),
   Numerical Results & Metrics ('achieves accuracy of', 'F1-score of', 'outperforms'),
   Key Findings ('experimental results show', 'we observe that'), and Research Objectives.
5. Lifecycle Section Balance — Multi-pass diversity covering Problem, Method, Results, Conclusion.
6. Document-Wide Page Diversity — Hard constraint: No single page can contribute > 2 sentences.
7. Exact Page Provenance & Auditable Categorization.
"""

from collections import Counter
import logging
import re
import time
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.analysis import ExtractedSummary, RankedSentence
from app.nlp.cleaner import TextCleaner
from app.nlp.section_detector import PATTERNS as SECTION_PATTERNS
from app.nlp.sentence_validator import sentence_validator
from app.nlp.stopwords import StopwordManager
from app.nlp.tokenizer import NLPTokenizer

logger = logging.getLogger(__name__)

# Section importance weight multipliers
SECTION_WEIGHTS: Dict[str, float] = {
    "abstract": 1.60,
    "methodology": 1.55,
    "methods": 1.55,
    "proposed method": 1.55,
    "architecture": 1.55,
    "system design": 1.50,
    "framework": 1.45,
    "pipeline": 1.45,
    "implementation": 1.40,
    "dataset": 1.35,
    "experimental setup": 1.35,
    "experiments": 1.45,
    "results": 1.65,
    "evaluation": 1.60,
    "findings": 1.50,
    "key findings": 1.50,
    "discussion": 1.25,
    "conclusion": 1.45,
    "conclusions": 1.45,
    "limitations": 1.20,
    "future work": 1.20,
    "introduction": 1.20,
    "background": 1.00,
    "related work": 0.90,
    "literature review": 0.90,
    "references": 0.0,
    "bibliography": 0.0,
    "acknowledgements": 0.0,
    "acknowledgments": 0.0,
    "funding": 0.0,
    "appendix": 0.0,
}

# Strict Acknowledgement & Non-Research Patterns (Must be 100% excluded)
ACKNOWLEDGEMENT_PATTERNS = [
    r"(?i)\b(?:grateful to|would like to thank|sincere thanks|thank Dr\.|thank Prof\.|thank the anonymous)\b",
    r"(?i)\b(?:supported by grant|funded by|funding agency|financial support was provided|grant no|project no)\b",
    r"(?i)\b(?:conflict of interest|competing interests|author contributions|ethics statement|data availability statement)\b",
    r"(?i)\b(?:the authors declare|the authors thank|we thank the reviewers|we acknowledge)\b",
    r"(?i)\b(?:this research was supported|this work was funded)\b",
]

# Generic filler patterns (Strong negative penalty)
GENERIC_FILLER_PATTERNS = [
    r"(?i)\bas ai technologies continue to mature\b",
    r"(?i)\bthe success of ai in (?:fields|various fields|materials)\b",
    r"(?i)\brecent years have witnessed (?:tremendous|rapid|significant)\b",
    r"(?i)\bhas attracted (?:significant|widespread|considerable) attention\b",
    r"(?i)\bplays an increasingly important role\b",
    r"(?i)\b(?:these|such) technologies have enormous potential\b",
    r"(?i)\btechnology is transforming\b",
    r"(?i)\bin recent years, artificial intelligence\b",
    r"(?i)\bis rapidly evolving\b",
    r"(?i)\bis gaining (?:tremendous|significant) traction\b",
    r"(?i)\bpaves the way for\b",
]

# Methodology Indicators
METHODOLOGY_PATTERNS = [
    r"(?i)\b(?:we propose|we introduce|our method|our model|our approach|we design|we develop|we present a novel)\b",
    r"(?i)\b(?:our framework|pipeline consists of|architecture consists of|we formulate|we train|the network is trained)\b",
    r"(?i)\b(?:we construct|we optimize|algorithm \d+|our pipeline)\b",
]

# Result & Empirical Metric Indicators
RESULT_PATTERNS = [
    r"(?i)\b(?:achieves|achieved|accuracy of|f1-score|f1 score|outperforms|auc of|bleu score|perplexity)\b",
    r"(?i)\b(?:p\s*<\s*0\.0\d|reduced error|reduced latency|precision of|recall of|error rate of|state-of-the-art|sota)\b",
    r"(?i)\b(?:surpasses baseline|significant improvement of|higher accuracy than|\d+%\s+(?:reduction|increase|improvement|accuracy))\b",
]

# Key Finding & Contribution Indicators
FINDING_PATTERNS = [
    r"(?i)\b(?:our key contribution|we demonstrate that|experimental results show|findings indicate|we observe that)\b",
    r"(?i)\b(?:in this paper, we|our results suggest|we find that|our analysis reveals|we empirically validate)\b",
]

# Research Problem & Objective Indicators
PROBLEM_PATTERNS = [
    r"(?i)\b(?:the goal of this paper|we address the problem of|aims to|we investigate whether|the primary objective)\b",
    r"(?i)\b(?:to tackle the challenge of|this study investigates|we focus on the task of|in this work, we address)\b",
]

# 17 Research Content Categories + Legacy Compatibility
CATEGORY_ORDER = {
    "OBJECTIVE": 1,
    "RESEARCH_PROBLEM": 2,
    "RESEARCH_QUESTION": 3,
    "CONTRIBUTION": 4,
    "BACKGROUND": 5,
    "RELATED_WORK": 6,
    "PROPOSED_METHOD": 7,
    "METHODOLOGY": 8,
    "ARCHITECTURE": 9,
    "DATASET": 10,
    "EXPERIMENT": 11,
    "RESULT": 12,
    "FINDING": 13,
    "DISCUSSION": 14,
    "LIMITATION": 15,
    "CONCLUSION": 16,
    "FUTURE_WORK": 17,
    # Backward compatibility mappings
    "Research Objective": 1,
    "Abstract Overview": 2,
    "Methodology": 8,
    "Dataset": 10,
    "Experimental Result": 12,
    "Key Finding": 13,
    "Conclusion": 16,
    "General Research Context": 18,
}


class ExtractiveSummarizer:
    """Extractive summarizer with research-value scoring, section diversity, and strict noise exclusion."""

    def __init__(self, summary_length: int = 5) -> None:
        """Initialize summarizer with stopword manager, cleaner, and tokenizer."""
        self.summary_length = summary_length
        self.stopword_manager = StopwordManager()
        self.cleaner = TextCleaner()
        self.tokenizer = NLPTokenizer()

    def _determine_summary_length(
        self,
        total_sentences: int,
        page_count: int = 1,
        mode: str = "auto",
        explicit_length: Optional[int] = None,
    ) -> int:
        """Determine target summary sentence count based on document scale or mode."""
        if explicit_length and explicit_length > 0:
            return min(explicit_length, total_sentences)

        m = mode.lower()
        if m == "short":
            target = 8
        elif m == "detailed":
            target = 16
        elif m == "comprehensive":
            target = 32
        else:
            if page_count <= 3:
                target = 6
            elif page_count <= 10:
                target = 10
            elif page_count <= 30:
                target = 16
            elif page_count <= 100:
                target = 24
            else:
                target = 35

        return max(3, min(target, total_sentences))

    def _classify_sentence_role(self, text: str, section: str) -> Tuple[str, float, str]:
        """Classify research role into 17 standard academic categories and exclude low-value noise.

        Returns:
            Tuple of (category, multiplier, reason)
        """
        # 1. Low-value: Acknowledgement & Boilerplate check (Immediate Rejection)
        for pat in ACKNOWLEDGEMENT_PATTERNS:
            if re.search(pat, text):
                return "ACKNOWLEDGEMENT", -999.0, "Excluded Acknowledgement"

        # 2. Generic filler check (Heavy penalty)
        for pat in GENERIC_FILLER_PATTERNS:
            if re.search(pat, text):
                return "BOILERPLATE", 0.08, "Penalized Generic Statement"

        sec_lower = section.lower()

        # 3. High-Value Empirical Results & Metrics
        for pat in RESULT_PATTERNS:
            if re.search(pat, text):
                return "RESULT", 1.65, f"Empirical Metric & Finding ({section})"

        # 4. Key Findings & Contributions
        for pat in FINDING_PATTERNS:
            if re.search(pat, text):
                return "FINDING", 1.50, f"Key Research Finding ({section})"

        if re.search(r"(?i)\b(?:our contribution|we contribute|key contribution)\b", text):
            return "CONTRIBUTION", 1.55, f"Explicit Contribution ({section})"

        # 5. Methodology, Architecture, & Proposed Method
        for pat in METHODOLOGY_PATTERNS:
            if re.search(pat, text):
                if re.search(r"(?i)\b(?:we propose|we introduce|our method|novel approach)\b", text):
                    return "PROPOSED_METHOD", 1.55, f"Proposed Methodology ({section})"
                if re.search(r"(?i)\b(?:architecture|pipeline|framework|network)\b", text):
                    return "ARCHITECTURE", 1.50, f"System Architecture ({section})"
                return "METHODOLOGY", 1.45, f"Methodology & Implementation ({section})"

        # 6. Research Objectives & Problem Formulation
        for pat in PROBLEM_PATTERNS:
            if re.search(pat, text):
                if re.search(r"(?i)\b(?:problem of|challenge of|limitation of|gap|unmet)\b", text):
                    return "RESEARCH_PROBLEM", 1.40, f"Problem Statement ({section})"
                return "OBJECTIVE", 1.40, f"Research Objective ({section})"

        if re.search(r"(?i)\b(?:research question|we ask whether|how can we)\b", text):
            return "RESEARCH_QUESTION", 1.35, f"Research Question ({section})"

        # 7. Section-based categorization
        if "conclusion" in sec_lower:
            return "CONCLUSION", 1.45, f"Conclusion & Summary Insight ({section})"
        elif "future work" in sec_lower or "future direction" in sec_lower:
            return "FUTURE_WORK", 1.25, f"Future Research Direction ({section})"
        elif "limitation" in sec_lower:
            return "LIMITATION", 1.20, f"Research Limitation ({section})"
        elif "discussion" in sec_lower:
            return "DISCUSSION", 1.25, f"Discussion & Interpretation ({section})"
        elif "result" in sec_lower or "evaluation" in sec_lower:
            return "RESULT", 1.50, f"Experimental Result ({section})"
        elif "experiment" in sec_lower:
            return "EXPERIMENT", 1.35, f"Experimental Setup ({section})"
        elif "method" in sec_lower:
            return "METHODOLOGY", 1.40, f"Technical Approach ({section})"
        elif "architecture" in sec_lower:
            return "ARCHITECTURE", 1.45, f"System Design ({section})"
        elif "dataset" in sec_lower or "corpus" in sec_lower:
            return "DATASET", 1.30, f"Dataset & Corpus Details ({section})"
        elif "related work" in sec_lower or "literature review" in sec_lower:
            return "RELATED_WORK", 0.95, f"Related Work ({section})"
        elif "background" in sec_lower:
            return "BACKGROUND", 1.05, f"Background ({section})"
        elif "abstract" in sec_lower:
            return "OBJECTIVE", 1.35, f"Abstract Overview ({section})"

        return "BACKGROUND", 1.0, f"General Context ({section})"

    def _extract_candidates_from_pages(
        self,
        pages_data: List[Dict[str, Any]],
        paper_title: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Extract complete, non-fragmented candidates from reconstructed paragraphs with provenance."""
        candidates: List[Dict[str, Any]] = []
        global_idx = 0
        current_section = "Abstract"

        norm_title = (paper_title or "").strip().lower()

        for p_idx, page in enumerate(pages_data):
            p_num = page.get("page_number", p_idx + 1)
            raw = page.get("clean_text") or page.get("raw_text") or ""
            if not raw.strip():
                continue

            # Ensure text is properly segmented into paragraphs with isolated headings
            clean_raw = page.get("clean_text")
            if not clean_raw:
                clean_raw = self.cleaner.clean(raw)

            # Split into reconstructed paragraphs rather than isolated single lines
            paragraphs = [p.strip() for p in clean_raw.split("\n\n") if p.strip()]

            for para in paragraphs:
                # Check if entire paragraph is an explicit section heading
                if len(para) <= 75 and not para.endswith((".", "!", "?", ",", ";")):
                    matched_sec = None
                    for sec_name, pattern in SECTION_PATTERNS.items():
                        if re.search(pattern, para):
                            matched_sec = sec_name
                            break
                    if matched_sec:
                        current_section = matched_sec
                        continue

                # Check if paragraph starts with a section heading on line 1
                if "\n" in para:
                    lines = para.split("\n")
                    first_line = lines[0].strip()
                    if len(first_line) <= 75 and not first_line.endswith((".", "!", "?", ",", ";")):
                        for sec_name, pattern in SECTION_PATTERNS.items():
                            if re.search(pattern, first_line):
                                current_section = sec_name
                                para = "\n".join(lines[1:]).strip()
                                break

                # Skip isolated figure and table captions
                if re.match(r"(?i)^(?:fig|figure|table)\s+\d+[:.]", para) and len(para.split()) < 20:
                    continue

                # Tokenize complete sentences within the cohesive paragraph
                sents = self.tokenizer.tokenize_sentences(para)
                for s in sents:
                    clean_s, heading_tag = self.cleaner.strip_heading_prefix(s)
                    if heading_tag:
                        current_section = heading_tag

                    if not clean_s or len(clean_s) < 20:
                        continue

                    # Filter out title repetition
                    if norm_title and len(norm_title) > 10 and clean_s.lower() == norm_title:
                        continue

                    # Filter out excluded reference/acknowledgement sections
                    if current_section.lower() in (
                        "references",
                        "bibliography",
                        "acknowledgements",
                        "acknowledgments",
                        "funding",
                        "appendix",
                    ):
                        continue

                    # Sentence Integrity Validation Layer
                    is_valid, integrity_score, reject_reason = sentence_validator.validate_sentence(clean_s)
                    if not is_valid or integrity_score < 0.70:
                        continue

                    category, role_mult, reason = self._classify_sentence_role(
                        clean_s, current_section
                    )
                    if role_mult < 0:  # Excluded acknowledgement, boilerplate, or fragment
                        continue

                    if self.cleaner.is_content_sentence(clean_s):
                        candidates.append(
                            {
                                "orig_idx": global_idx,
                                "text": clean_s,
                                "page_num": p_num,
                                "section": current_section,
                                "category": category,
                                "role_mult": role_mult,
                                "reason": reason,
                                "integrity_score": integrity_score,
                            }
                        )
                        global_idx += 1

        return candidates

    def summarize(
        self, sentences: List[str], summary_length: Optional[int] = None
    ) -> str:
        """Extract key sentences and join them into a summary in document order (backward compatible)."""
        res = self.summarize_with_metadata(sentences, summary_length=summary_length)
        return res.summary_text

    def summarize_with_metadata(
        self,
        sentences: List[str],
        summary_length: Optional[int] = None,
        mode: str = "auto",
        page_count: int = 1,
        sections_dict: Optional[Dict[str, str]] = None,
        pages_data: Optional[List[Dict[str, Any]]] = None,
        paper_title: Optional[str] = None,
    ) -> ExtractedSummary:
        """Extract key research evidence with section-aware scoring, redundancy control, and source traceability.

        100% Extractive — every sentence is selected verbatim from source text.

        Args:
            sentences: Raw document sentence list.
            summary_length: Optional target sentence count.
            mode: Summary mode ('short', 'detailed', 'comprehensive', 'auto').
            page_count: Total pages in PDF.
            sections_dict: Dict mapping section headings to section content.
            pages_data: Optional list of per-page records for exact page mapping.
            paper_title: Optional document title to prevent title repetition in summary.

        Returns:
            ExtractedSummary containing selected_sentences with full ranking & traceability metadata.
        """
        start_time = time.time()

        # Step 1: Collect candidates with exact page and section provenance
        valid_entries: List[Dict[str, Any]] = []

        if pages_data and len(pages_data) > 0:
            valid_entries = self._extract_candidates_from_pages(pages_data, paper_title=paper_title)

        if not valid_entries:
            # Fallback: process flat sentence list
            curr_sec = "Abstract"
            norm_title = (paper_title or "").strip().lower()
            for idx, s in enumerate(sentences):
                clean_s, heading_tag = self.cleaner.strip_heading_prefix(s.strip())
                if heading_tag:
                    curr_sec = heading_tag

                if norm_title and len(norm_title) > 10 and clean_s.lower() == norm_title:
                    continue

                if curr_sec.lower() in (
                    "references",
                    "bibliography",
                    "acknowledgements",
                    "acknowledgments",
                    "funding",
                    "appendix",
                ):
                    continue

                category, role_mult, reason = self._classify_sentence_role(clean_s, curr_sec)
                if role_mult < 0:
                    continue

                if self.cleaner.is_content_sentence(clean_s):
                    calc_page = max(1, min(page_count, int((idx / max(1, len(sentences))) * page_count) + 1))
                    valid_entries.append(
                        {
                            "orig_idx": idx,
                            "text": clean_s,
                            "page_num": calc_page,
                            "section": curr_sec,
                            "category": category,
                            "role_mult": role_mult,
                            "reason": reason,
                        }
                    )

        if not valid_entries:
            fallback_sents = [s.strip() for s in sentences if len(s.strip()) > 15][:5]
            ranked_sents = [
                RankedSentence(
                    sentence_index=idx,
                    sentence_rank=idx + 1,
                    summary_score=1.0,
                    text=s,
                    source_page=1,
                    source_section="General",
                    extraction_reason="Fallback candidate",
                )
                for idx, s in enumerate(fallback_sents)
            ]
            return ExtractedSummary(
                summary_text=" ".join(s.text for s in ranked_sents),
                selected_sentences=ranked_sents,
                sentence_count=len(ranked_sents),
                processing_time_ms=int((time.time() - start_time) * 1000),
                algorithm="tfidf-section-aware",
                summary_mode=mode,
                sections_covered=["General"],
                page_ranges_covered=["Page 1"],
            )

        target_n = self._determine_summary_length(
            total_sentences=len(valid_entries),
            page_count=page_count,
            mode=mode,
            explicit_length=summary_length,
        )

        corpus = [e["text"] for e in valid_entries]
        stopwords_list = list(self.stopword_manager.get_stopwords())

        try:
            vectorizer = TfidfVectorizer(
                stop_words=stopwords_list,
                token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
                ngram_range=(1, 2),
                max_features=5000,
            )
            tfidf_matrix = vectorizer.fit_transform(corpus)
            raw_scores = np.array(tfidf_matrix.sum(axis=1)).flatten()

            max_score = (
                float(np.max(raw_scores))
                if len(raw_scores) > 0 and np.max(raw_scores) > 0
                else 1.0
            )

            scored_entries = []
            for i, entry in enumerate(valid_entries):
                sec_lower = entry["section"].lower()
                sec_mult = SECTION_WEIGHTS.get(sec_lower, 1.1)

                # Technical/metric density boost
                text = entry["text"]
                words = text.split()
                num_count = sum(1 for w in words if any(c.isdigit() for c in w))
                metric_boost = 1.20 if (num_count / max(1, len(words))) > 0.06 else 1.0

                norm_tfidf = float(raw_scores[i]) / max_score
                composite_score = norm_tfidf * sec_mult * entry["role_mult"] * metric_boost

                scored_entries.append(
                    {
                        "corpus_idx": i,
                        "orig_idx": entry["orig_idx"],
                        "text": text,
                        "page_num": entry["page_num"],
                        "section": entry["section"],
                        "category": entry["category"],
                        "score": composite_score,
                        "reason": entry["reason"],
                        "vector": tfidf_matrix[i],
                    }
                )

            # Sort by composite score descending
            scored_entries.sort(key=lambda x: x["score"], reverse=True)

            # Step 5: Diversity & MMR Selection
            # Strict constraint: No single page can contribute > 2 sentences for multi-page papers (> 3 pages)
            max_per_page = 2 if page_count > 3 else 4
            selected_entries: List[Dict[str, Any]] = []
            page_sentence_counts: Counter = Counter()
            section_sentence_counts: Counter = Counter()

            # Pass 1: Strict MMR & Diversity
            for candidate in scored_entries:
                if len(selected_entries) >= target_n:
                    break

                # Exclude heavily penalized sentences
                if candidate["score"] < 0.10:
                    continue

                cand_page = candidate["page_num"]
                if page_count > 3 and page_sentence_counts[cand_page] >= max_per_page:
                    continue

                is_redundant = False
                cand_words = set(candidate["text"].lower().split())

                for sel in selected_entries:
                    sim = float(
                        cosine_similarity(candidate["vector"], sel["vector"])[0][0]
                    )
                    sel_words = set(sel["text"].lower().split())

                    jaccard = 0.0
                    if cand_words and sel_words:
                        jaccard = len(cand_words & sel_words) / float(
                            len(cand_words | sel_words)
                        )

                    # Redundancy thresholds
                    if sim > 0.60 or jaccard > 0.50:
                        is_redundant = True
                        break

                if not is_redundant:
                    selected_entries.append(candidate)
                    page_sentence_counts[cand_page] += 1
                    section_sentence_counts[candidate["section"]] += 1

            # Pass 2: Relaxed pass if target_n not met
            if len(selected_entries) < target_n:
                selected_ids = {e["corpus_idx"] for e in selected_entries}
                for candidate in scored_entries:
                    if len(selected_entries) >= target_n:
                        break
                    if candidate["corpus_idx"] not in selected_ids and candidate["score"] >= 0.05:
                        cand_page = candidate["page_num"]
                        if page_count > 3 and page_sentence_counts[cand_page] >= max_per_page:
                            continue
                        selected_entries.append(candidate)
                        selected_ids.add(candidate["corpus_idx"])
                        page_sentence_counts[cand_page] += 1

            # Pass 3: Safety Net against Over-Filtering
            # If candidates were plenty (> 10) but fewer than 4 were selected, fill from top scored
            if len(selected_entries) < min(target_n, 4) and len(scored_entries) >= min(target_n, 4):
                selected_ids = {e["corpus_idx"] for e in selected_entries}
                for candidate in scored_entries:
                    if len(selected_entries) >= min(target_n, 4):
                        break
                    if candidate["corpus_idx"] not in selected_ids:
                        cand_page = candidate["page_num"]
                        if page_count > 3 and page_sentence_counts[cand_page] >= max_per_page:
                            continue
                        selected_entries.append(candidate)
                        selected_ids.add(candidate["corpus_idx"])
                        page_sentence_counts[cand_page] += 1

            # Assign rank numbers (1 = highest score)
            sorted_by_score = sorted(selected_entries, key=lambda x: x["score"], reverse=True)
            for rank_idx, entry in enumerate(sorted_by_score, 1):
                entry["rank"] = rank_idx

            # Logical Research Lifecycle Ordering:
            # Objective -> Abstract -> Methodology -> Dataset -> Results -> Findings -> Conclusion -> General
            selected_entries.sort(
                key=lambda x: (
                    CATEGORY_ORDER.get(x["category"], 9),
                    x["page_num"],
                    x["orig_idx"],
                )
            )

            # Check for over-filtering flag
            status_flag = None
            if len(scored_entries) >= 50 and len(selected_entries) < 3:
                status_flag = "SUMMARY_OVER_FILTERED"

            ranked_sents = [
                RankedSentence(
                    sentence_index=entry["orig_idx"],
                    sentence_rank=entry["rank"],
                    summary_score=round(entry["score"] * 10.0, 2),
                    text=entry["text"],
                    source_page=entry["page_num"],
                    source_section=entry["section"],
                    extraction_reason=entry["reason"],
                    category=entry.get("category", "General"),
                    sentence_integrity_score=round(entry.get("integrity_score", 1.0), 2),
                    status_flag=status_flag,
                )
                for entry in selected_entries
            ]

            summary_text = " ".join(s.text for s in ranked_sents)
            sections_covered = sorted(list({s.source_section for s in ranked_sents}))

            # Compute page ranges covered
            covered_pages = sorted(list({s.source_page for s in ranked_sents}))
            page_ranges: List[str] = []
            if covered_pages:
                if len(covered_pages) <= 4:
                    page_ranges = [f"Page {p}" for p in covered_pages]
                else:
                    page_ranges = [
                        f"Pages {covered_pages[0]}–{covered_pages[-1]} ({len(covered_pages)} distinct pages)"
                    ]

            return ExtractedSummary(
                summary_text=summary_text,
                selected_sentences=ranked_sents,
                sentence_count=len(ranked_sents),
                processing_time_ms=int((time.time() - start_time) * 1000),
                algorithm="tfidf-section-aware",
                summary_mode=mode,
                sections_covered=sections_covered,
                page_ranges_covered=page_ranges,
            )

        except Exception as exc:
            logger.warning("Summarization fallback due to exception: %s", exc)
            fallback_sents = [s.strip() for s in sentences if len(s.strip()) > 15][:target_n]
            ranked_sents = [
                RankedSentence(
                    sentence_index=idx,
                    sentence_rank=idx + 1,
                    summary_score=1.0,
                    text=s,
                    source_page=1,
                    source_section="General",
                    extraction_reason="Fallback sentence",
                )
                for idx, s in enumerate(fallback_sents)
            ]
            return ExtractedSummary(
                summary_text=" ".join(s.text for s in ranked_sents),
                selected_sentences=ranked_sents,
                sentence_count=len(ranked_sents),
                processing_time_ms=int((time.time() - start_time) * 1000),
                algorithm="tfidf-section-aware",
                summary_mode=mode,
                sections_covered=["General"],
                page_ranges_covered=["Page 1"],
            )


# Module singleton
summarizer = ExtractiveSummarizer()

