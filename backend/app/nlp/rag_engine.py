"""Strict Paper-Grounded RAG Engine — Local Information Retrieval & Evidence Synthesis.

Module responsibility:
1. Chunk paper text into page-aware and section-aware passages with provenance metadata.
2. Build an in-memory TF-IDF vector retrieval index per paper.
3. Retrieve top-K relevant chunks with cosine similarity scoring.
4. Support direct metadata lookups (summary, keywords, entities, topics, stats, comparison).
5. Synthesize answers strictly using retrieved paper evidence.
6. If query cannot be answered from the paper, strictly refuse without hallucinating:
   "I couldn't find that information in the uploaded paper."
7. Provide exact source page citations, section categories, and evidence quote snippets.
"""

from dataclasses import dataclass
import logging
import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models.analysis import AnalysisResult
from app.models.chat import ChatResponse
from app.models.comparison import ComparisonResult
from app.nlp.stopwords import StopwordManager
from app.store import rag_store

logger = logging.getLogger(__name__)


@dataclass
class TextChunk:
    """A single section/page-aware document passage."""

    chunk_id: str
    paper_id: str
    page_number: int
    section_name: str
    text: str
    word_count: int


class PaperRAGEngine:
    """In-memory TF-IDF retrieval index and strict paper-grounded question answerer."""

    def __init__(self) -> None:
        """Initialize RAG engine with stopword manager."""
        self.stopword_manager = StopwordManager()

    def build_chunks(
        self,
        paper_id: str,
        analysis: AnalysisResult,
        pages_data: Optional[List[Dict[str, Any]]] = None,
    ) -> List[TextChunk]:
        """Split document into page-aware and section-aware passages.

        Args:
            paper_id: UUID of paper.
            analysis: Stored AnalysisResult.
            pages_data: Optional per-page records.

        Returns:
            List of TextChunk objects with page and section provenance.
        """
        chunks: List[TextChunk] = []
        chunk_idx = 0

        # Method 1: If page records are available, chunk page-by-page
        if pages_data:
            for p in pages_data:
                p_num = p.get("page_number", 1)
                text = p.get("clean_text") or p.get("raw_text") or ""
                if not text.strip() or len(text.strip()) < 30:
                    continue

                paragraphs = [par.strip() for par in text.split("\n\n") if len(par.strip()) > 25]
                if not paragraphs:
                    paragraphs = [text.strip()]

                for par in paragraphs:
                    words = par.split()
                    if len(words) > 220:
                        step = 160
                        overlap = 35
                        for i in range(0, len(words), step - overlap):
                            sub_words = words[i : i + step]
                            if len(sub_words) < 20:
                                continue
                            chunk_text = " ".join(sub_words)
                            chunk_id = f"{paper_id}_c_{chunk_idx + 1}"
                            chunks.append(
                                TextChunk(
                                    chunk_id=chunk_id,
                                    paper_id=paper_id,
                                    page_number=p_num,
                                    section_name="Document Text",
                                    text=chunk_text,
                                    word_count=len(sub_words),
                                )
                            )
                            chunk_idx += 1
                    else:
                        chunk_id = f"{paper_id}_c_{chunk_idx + 1}"
                        chunks.append(
                            TextChunk(
                                chunk_id=chunk_id,
                                paper_id=paper_id,
                                page_number=p_num,
                                section_name="Document Text",
                                text=par,
                                word_count=len(words),
                            )
                        )
                        chunk_idx += 1

        # Method 2: Chunk from sections dict if available
        elif analysis.sections:
            for sec_name, sec_text in analysis.sections.items():
                if not sec_text.strip():
                    continue
                pars = [p.strip() for p in sec_text.split("\n\n") if len(p.strip()) > 25]
                for par in pars:
                    chunk_id = f"{paper_id}_c_{chunk_idx + 1}"
                    chunks.append(
                        TextChunk(
                            chunk_id=chunk_id,
                            paper_id=paper_id,
                            page_number=1,
                            section_name=sec_name,
                            text=par,
                            word_count=len(par.split()),
                        )
                    )
                    chunk_idx += 1

        # Method 3: Fallback from summary
        if not chunks and analysis.summary:
            chunk_id = f"{paper_id}_c_1"
            chunks.append(
                TextChunk(
                    chunk_id=chunk_id,
                    paper_id=paper_id,
                    page_number=1,
                    section_name="Summary",
                    text=analysis.summary,
                    word_count=len(analysis.summary.split()),
                )
            )

        return chunks

    def index_paper(
        self,
        paper_id: str,
        analysis: AnalysisResult,
        pages_data: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Build and cache TF-IDF vector index over document chunks.

        Args:
            paper_id: UUID of paper.
            analysis: Stored AnalysisResult.
            pages_data: Optional per-page records.
        """
        chunks = self.build_chunks(paper_id, analysis, pages_data)
        if not chunks:
            return

        corpus = [c.text for c in chunks]
        stopwords_list = list(self.stopword_manager.get_stopwords())

        try:
            vectorizer = TfidfVectorizer(
                stop_words=stopwords_list,
                token_pattern=r"(?u)\b[a-zA-Z0-9_\-\.]{2,}\b",
                ngram_range=(1, 2),
                max_features=10000,
            )
            tfidf_matrix = vectorizer.fit_transform(corpus)

            rag_store[paper_id] = {
                "chunks": chunks,
                "vectorizer": vectorizer,
                "matrix": tfidf_matrix,
            }
            logger.info("Built RAG index for paper %s with %d chunks", paper_id, len(chunks))
        except Exception as exc:
            logger.warning("Failed building RAG vector index for %s: %s", paper_id, exc)

    def retrieve(
        self, paper_id: str, query: str, top_k: int = 4
    ) -> List[Tuple[TextChunk, float]]:
        """Retrieve top-K relevant chunks for a user query.

        Args:
            paper_id: UUID of paper context.
            query: User question string.
            top_k: Number of chunks to retrieve.

        Returns:
            List of (TextChunk, similarity_score) tuples sorted by score descending.
        """
        if paper_id not in rag_store:
            return []

        index_data = rag_store[paper_id]
        chunks: List[TextChunk] = index_data["chunks"]
        vectorizer: TfidfVectorizer = index_data["vectorizer"]
        matrix = index_data["matrix"]

        try:
            q_vec = vectorizer.transform([query])
            scores = cosine_similarity(q_vec, matrix)[0]

            scored_indices = [
                (idx, float(scores[idx]))
                for idx in range(len(scores))
                if scores[idx] > 0.04
            ]
            scored_indices.sort(key=lambda x: x[1], reverse=True)

            return [(chunks[idx], score) for idx, score in scored_indices[:top_k]]
        except Exception as exc:
            logger.warning("Retrieval exception for query '%s': %s", query, exc)
            return []

    def answer_query(
        self,
        paper_id: str,
        query: str,
        analysis: AnalysisResult,
        pages_data: Optional[List[Dict[str, Any]]] = None,
        comparison: Optional[ComparisonResult] = None,
    ) -> ChatResponse:
        """Generate strict paper-grounded answer with source citations.

        Args:
            paper_id: UUID of paper context.
            query: User question.
            analysis: Stored AnalysisResult.
            pages_data: Optional page records.
            comparison: Optional comparison result.

        Returns:
            ChatResponse with answer, source_pages, source_sections, evidence_snippets.
        """
        q_lower = query.lower().strip()

        # 1. Summary query
        if any(w in q_lower for w in ["summarize", "summary", "overview"]):
            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=f"**Executive Summary for '{analysis.title}':**\n\n{analysis.summary}",
                intent="summary_lookup",
                relevant_context=[analysis.summary],
                source_pages=[1],
                source_sections=["Abstract / Summary"],
                evidence_snippets=[analysis.summary[:300]],
                is_grounded=True,
            )

        # 2. Keywords query
        if any(w in q_lower for w in ["keyword", "key word", "keywords", "tfidf", "terminology"]):
            kws = [f"• **{k.keyword}** (Score: {k.score:.3f})" for k in analysis.keywords[:10]]
            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=f"**Key Technical Terms in '{analysis.title}':**\n\n" + "\n".join(kws),
                intent="keyword_lookup",
                relevant_context=[k.keyword for k in analysis.keywords[:10]],
                source_pages=[1],
                source_sections=["Keywords"],
                evidence_snippets=[f"Top extracted keywords: {', '.join(k.keyword for k in analysis.keywords[:8])}"],
                is_grounded=True,
            )

        # 3. Entities query
        if any(w in q_lower for w in ["entit", "ner", "person", "org", "location", "who"]):
            has_ents = any(len(items) > 0 for items in analysis.entities.values())
            if not has_ents:
                return ChatResponse(
                    paper_id=paper_id,
                    query=query,
                    answer=f"No named entities were detected in **'{analysis.title}'**.",
                    intent="entity_lookup",
                    relevant_context=[],
                    source_pages=[],
                    source_sections=[],
                    evidence_snippets=[],
                    is_grounded=True,
                )

            ent_lines = []
            for label, items in analysis.entities.items():
                if items:
                    sample = ", ".join(items[:6])
                    ent_lines.append(f"• **{label}** ({len(items)}): {sample}")

            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=f"**Named Entities Extracted from '{analysis.title}':**\n\n" + "\n".join(ent_lines),
                intent="entity_lookup",
                relevant_context=[f"{k}: {', '.join(v[:5])}" for k, v in analysis.entities.items() if v],
                source_pages=[1],
                source_sections=["Named Entities"],
                evidence_snippets=[", ".join(f"{k}: {', '.join(v[:3])}" for k, v in analysis.entities.items() if v)],
                is_grounded=True,
            )

        # 4. Topics query
        if any(w in q_lower for w in ["topic", "lda", "cluster", "theme"]):
            topic_lines = [
                f"• **Topic #{t.topic_id + 1}** (Weight: {t.weight:.2f}): {', '.join(t.keywords[:6])}"
                for t in analysis.topics
            ]
            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=f"**Discovered Latent Topics (LDA) in '{analysis.title}':**\n\n" + "\n".join(topic_lines),
                intent="topic_lookup",
                relevant_context=[", ".join(t.keywords) for t in analysis.topics],
                source_pages=[1],
                source_sections=["Topics"],
                evidence_snippets=[f"Topic #{t.topic_id+1}: {', '.join(t.keywords[:5])}" for t in analysis.topics],
                is_grounded=True,
            )

        # 5. Statistics query
        if any(w in q_lower for w in ["stat", "word count", "sentence count", "token", "length", "reading time", "diversity"]):
            s = analysis.statistics
            stats_text = (
                f"**Document Statistics for '{analysis.title}':**\n\n"
                f"• **Word Count:** {s.word_count:,}\n"
                f"• **Unique Words:** {s.unique_words:,}\n"
                f"• **Sentence Count:** {s.sentence_count:,}\n"
                f"• **Token Count:** {s.token_count:,}\n"
                f"• **Average Sentence Length:** {s.avg_sentence_length:.1f} words\n"
                f"• **Lexical Diversity:** {s.lexical_diversity * 100:.1f}%\n"
                f"• **Est. Reading Time:** {s.reading_time_minutes:.1f} minutes"
            )
            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=stats_text,
                intent="statistics_lookup",
                relevant_context=[f"Words: {s.word_count}", f"Sentences: {s.sentence_count}"],
                source_pages=[1],
                source_sections=["Statistics"],
                evidence_snippets=[f"Words: {s.word_count}, Sentences: {s.sentence_count}, Unique: {s.unique_words}"],
                is_grounded=True,
            )

        # 6. Comparison query
        if any(w in q_lower for w in ["compar", "differ", "versus", "vs", "similarity"]) and comparison:
            sc = comparison.similarity_scores
            overall = getattr(sc, "overall", sc.get("overall", 0.0) if isinstance(sc, dict) else 0.0)
            cosine = getattr(sc, "cosine", sc.get("cosine", 0.0) if isinstance(sc, dict) else 0.0)
            jaccard = getattr(sc, "jaccard", sc.get("jaccard", 0.0) if isinstance(sc, dict) else 0.0)
            kw_c = comparison.keyword_comparison
            shared_kws = getattr(kw_c, "shared_keywords", kw_c.get("shared_keywords", []) if isinstance(kw_c, dict) else [])
            p2_title = getattr(comparison, "paper_2_title", "Second Paper")
            ans = (
                f"**Paper Comparison between '{analysis.title}' and '{p2_title}':**\n\n"
                f"• **Overall Similarity:** {overall * 100:.1f}%\n"
                f"• **Cosine Similarity:** {cosine * 100:.1f}%\n"
                f"• **Keyword Jaccard Overlap:** {jaccard * 100:.1f}%\n"
                f"• **Shared Keywords:** {', '.join(shared_kws[:8]) if shared_kws else 'None'}"
            )
            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=ans,
                intent="comparison_lookup",
                relevant_context=[f"Overall Similarity: {overall:.2f}"],
                source_pages=[1],
                source_sections=["Comparison"],
                evidence_snippets=[f"Overall similarity: {overall*100:.1f}%"],
                is_grounded=True,
            )

        # Ensure RAG index exists for general question retrieval
        if paper_id not in rag_store:
            self.index_paper(paper_id, analysis, pages_data)

        retrieved = self.retrieve(paper_id, query, top_k=4)

        # If no relevant chunks retrieved or max similarity is extremely low (<0.07)
        if not retrieved or retrieved[0][1] < 0.07:
            return ChatResponse(
                paper_id=paper_id,
                query=query,
                answer=(
                    f"I couldn't find that information in the uploaded paper **'{analysis.title}'**.\n\n"
                    f"My responses are strictly grounded in this document's text. You can ask about its methodology, architecture, datasets, findings, or experimental results."
                ),
                intent="general_lookup",
                relevant_context=[],
                source_pages=[],
                source_sections=[],
                evidence_snippets=[],
                is_grounded=False,
            )

        # Synthesize grounded answer from top retrieved evidence passages
        source_pages: List[int] = []
        source_sections: List[str] = []
        evidence_snippets: List[str] = []
        answer_paragraphs: List[str] = []

        for chunk, score in retrieved:
            if chunk.page_number not in source_pages:
                source_pages.append(chunk.page_number)
            if chunk.section_name not in source_sections:
                source_sections.append(chunk.section_name)

            clean_snippet = chunk.text.strip()
            if len(clean_snippet) > 350:
                clean_snippet = clean_snippet[:350] + "..."
            evidence_snippets.append(clean_snippet)

            page_ref = f"(Page {chunk.page_number})"
            answer_paragraphs.append(f'• "{clean_snippet}" {page_ref}')

        pages_str = ", ".join(f"Page {p}" for p in sorted(source_pages))
        formatted_answer = (
            f"Based on **'{analysis.title}'** ({pages_str}), here is the relevant evidence addressing your question:\n\n"
            + "\n\n".join(answer_paragraphs)
        )

        intent = (
            "content_lookup"
            if any(w in q_lower for w in ["find", "search", "locate", "discussing"])
            else "rag_answer"
        )

        return ChatResponse(
            paper_id=paper_id,
            query=query,
            answer=formatted_answer,
            intent=intent,
            relevant_context=evidence_snippets,
            source_pages=sorted(source_pages),
            source_sections=source_sections,
            evidence_snippets=evidence_snippets,
            is_grounded=True,
        )


rag_engine = PaperRAGEngine()
