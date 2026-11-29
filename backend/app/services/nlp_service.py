"""NLP Service — Phase 3 & Full Document Intelligence Pipeline.

Orchestrates all NLP modules in strict required pipeline order:
1. Raw cleaned text
2. Sentence segmentation
3. Tokenization
4. Stopword removal
5. Lemmatization
6. POS tagging
7. Named Entity Recognition with Normalization & Validation
8. Keyword Extraction
9. Topic Modeling
10. Extractive Summarization with Document-Wide Page Diversity
11. Statistics Generation
12. PDF Visual Diagram Extraction & Validation
13. Architecture & Conclusion Analysis
14. Paper-Grounded RAG Index Creation
15. Structured Analysis Response (AnalysisResult)

Rule C-02: Pure NLP modules belong in app/nlp/, orchestration belongs ONLY here.
"""

from collections import Counter
import logging
import time
from typing import Any, List

from app.models.analysis import (
    AnalysisMetadata,
    AnalysisResult,
    EntityItem,
    KeywordItem,
    TopicItem,
    WordFreqItem,
)
from app.nlp.keyword_extractor import KeywordExtractor
from app.nlp.lemmatizer import NLPLemmatizer
from app.nlp.ner import NERExtractor
from app.nlp.pos_tagger import POSTagger
from app.nlp.rag_engine import rag_engine
from app.nlp.section_detector import SectionDetector
from app.nlp.statistics import TextStatistics
from app.nlp.stopwords import StopwordManager
from app.nlp.summarizer import ExtractiveSummarizer
from app.nlp.tokenizer import NLPTokenizer
from app.nlp.topic_modeler import TopicModeler
from app.store import PaperRecord, analysis_store, history_store, status_store

logger = logging.getLogger(__name__)


class NLPService:
    """Orchestrates the complete NLP analysis pipeline with full document coverage."""

    def __init__(self):
        """Initialize all NLP pipeline components."""
        self.tokenizer = NLPTokenizer()
        self.stopword_manager = StopwordManager()
        self.lemmatizer = NLPLemmatizer()
        self.pos_tagger = POSTagger()
        self.ner_extractor = NERExtractor()
        self.keyword_extractor = KeywordExtractor(top_n=20)
        self.topic_modeler = TopicModeler(n_topics=5, random_state=42)
        self.summarizer = ExtractiveSummarizer(summary_length=5)
        self.section_detector = SectionDetector()

    def _update_status(
        self,
        paper_id: str,
        stage: str,
        progress: int,
        state: str = "Processing",
        error: str | None = None,
    ):
        """Update real-time processing status record in status_store."""
        if paper_id in status_store:
            record = status_store[paper_id]
            start_t = record.get("start_time", time.time())
            elapsed = round(time.time() - start_t, 1)

            est_rem = (
                round((elapsed / progress) * (100 - progress), 1)
                if 5 < progress < 100
                else None
            )

            status_store[paper_id].update(
                {
                    "state": state,
                    "current_stage": stage,
                    "progress_percentage": progress,
                    "elapsed_time_seconds": elapsed,
                    "estimated_remaining_seconds": est_rem,
                    "error_message": error,
                }
            )

    def analyze_paper(self, paper: PaperRecord) -> AnalysisResult:
        """Run the full NLP pipeline on an uploaded PaperRecord.

        Args:
            paper: PaperRecord stored in paper_store.

        Returns:
            AnalysisResult Pydantic model populated with complete analytics.
        """
        start_time = time.time()
        pid = paper.paper_id
        pages_data = getattr(paper, "pages", [])

        # Step 1: Raw cleaned text
        self._update_status(pid, "Cleaning Text...", 20)
        text = paper.clean_text or paper.raw_text or ""

        # Step 2: Sentence segmentation & Tokenization
        self._update_status(pid, "Tokenizing & Segmenting Sentences...", 35)
        sentences = self.tokenizer.tokenize_sentences(text)
        tokens = self.tokenizer.tokenize_words(text)
        token_count, sentence_count, paragraph_count = self.tokenizer.get_counts(text)

        # Update sentence count in document stats
        if paper.document_stats:
            paper.document_stats.total_sentences = sentence_count

        # Step 3: Stopword removal & Lemmatization
        self._update_status(pid, "Lemmatizing & POS Tagging...", 45)
        filtered_tokens = self.stopword_manager.remove_stopwords(tokens)
        lemmas, _ = self.lemmatizer.lemmatize(" ".join(filtered_tokens))
        clean_lemmas = [
            lem
            for lem in lemmas
            if len(lem) >= 2 and not self.stopword_manager.is_stopword(lem)
        ]

        pos_distribution = self.pos_tagger.get_pos_distribution(text)

        # Step 4: Named Entity Recognition with Normalization & Validation
        self._update_status(pid, "Running Named Entity Recognition...", 60)
        rich_entities: List[EntityItem] = self.ner_extractor.extract_rich_entities(
            text, pages_data=pages_data
        )
        entities = {label: [] for label in ["PERSON", "ORG", "GPE", "DATE", "PRODUCT", "EVENT", "LAW", "WORK_OF_ART"]}
        for ent in rich_entities:
            if ent.label in entities:
                entities[ent.label].append(ent.name)

        # Step 5: Keyword Extraction
        self._update_status(pid, "Extracting Keywords & Key Phrases...", 75)
        raw_keywords = self.keyword_extractor.extract_keywords(
            sentences if sentences else [text], top_n=20
        )
        keywords = [KeywordItem(keyword=kw, score=score) for kw, score in raw_keywords]

        # Step 6: Topic Modeling
        self._update_status(pid, "Generating Topic Models...", 85)
        raw_topics = self.topic_modeler.model_topics(sentences if sentences else [text])
        topics = [
            TopicItem(
                topic_id=t["topic_id"],
                keywords=t["keywords"],
                weight=t["weight"],
            )
            for t in raw_topics
        ]

        # Step 7: Extractive Summarization (with Document-Wide Page Diversity) & Statistics
        self._update_status(
            pid, "Generating Document-Wide Extractive Summary...", 88
        )
        summary_sentences = sentences if sentences else [text]
        sections = self.section_detector.detect_sections(text)

        extracted_summary = self.summarizer.summarize_with_metadata(
            summary_sentences,
            summary_length=None,
            mode="auto",
            page_count=paper.page_count,
            sections_dict=sections,
            pages_data=pages_data,
            paper_title=paper.title,
        )

        summary = extracted_summary.summary_text

        statistics = TextStatistics.generate_statistics(
            raw_text=text,
            clean_tokens=clean_lemmas,
            sentences=sentences,
            token_count=token_count,
            paragraph_count=paragraph_count,
        )

        top_words_counts = Counter(clean_lemmas).most_common(30)
        top_words = [
            WordFreqItem(word=word, count=count) for word, count in top_words_counts
        ]

        # Step 8: PDF Visual Diagram Extraction & Validation
        self._update_status(pid, "Extracting Visual Diagrams & Figures...", 90)
        extracted_diagrams = []
        try:
            from app.config import settings
            from app.nlp.diagram_extractor import PDFDiagramExtractor

            pdf_disk_path = settings.upload_dir / f"{paper.paper_id}.pdf"
            if pdf_disk_path.exists():
                diag_extractor = PDFDiagramExtractor()
                extracted_diagrams = diag_extractor.extract_diagrams(
                    pdf_path=pdf_disk_path,
                    paper_id=paper.paper_id,
                    max_diagrams=6,
                )
        except Exception as exc:
            logger.warning("Diagram extraction failed for %s: %s", pid, exc)

        # Step 9: Document Structure Tree Parsing
        self._update_status(pid, "Parsing Document Structure Tree...", 92)
        doc_structure = []
        try:
            from app.nlp.structure_parser import DocumentStructureParser

            struct_parser = DocumentStructureParser()
            doc_structure = struct_parser.parse_structure(
                text, page_count=paper.page_count
            )
        except Exception as exc:
            logger.warning("Structure parsing failed for %s: %s", pid, exc)

        # Step 10: Important Findings & Result Metrics Analysis
        self._update_status(
            pid, "Extracting Key Findings & Experimental Metrics...", 94
        )
        findings_list, metrics_list = [], []
        try:
            from app.nlp.findings_analyzer import ImportantFindingsAnalyzer

            findings_analyzer = ImportantFindingsAnalyzer()
            findings_list, metrics_list = findings_analyzer.analyze_findings(
                text, page_count=paper.page_count
            )
        except Exception as exc:
            logger.warning("Findings analysis failed for %s: %s", pid, exc)

        # Step 11: Architecture Analysis (Phase 6)
        self._update_status(pid, "Detecting Architecture & Framework Sections...", 96)
        arch_analysis = None
        try:
            from app.services.architecture_service import architecture_service

            arch_analysis = architecture_service.analyze(
                paper_id=paper.paper_id, text=text, page_count=paper.page_count
            )
        except Exception as exc:
            logger.warning("Architecture analysis failed: %s", exc)

        # Step 12: Conclusion Analysis (Phase 6)
        self._update_status(pid, "Extracting Conclusion & Key Takeaways...", 95)
        conc_analysis = None
        try:
            from app.services.conclusion_service import conclusion_service

            conc_analysis = conclusion_service.analyze(
                paper_id=paper.paper_id, text=text, page_count=paper.page_count
            )
        except Exception as exc:
            logger.warning("Conclusion analysis failed: %s", exc)

        # Step 12b: Extractive Paper Overview (100% Source-Backed High-Level Intelligence)
        self._update_status(pid, "Extracting Paper Overview & Research Motive...", 97)
        paper_overview = None
        try:
            from app.nlp.paper_overview import paper_overview_extractor
            from app.models.analysis import PaperOverview

            overview_dict = paper_overview_extractor.extract_overview(
                pages_data=pages_data,
                paper_title=paper.title or paper.filename,
                keywords=[k.keyword for k in keywords],
            )
            paper_overview = PaperOverview(**overview_dict)
        except Exception as exc:
            logger.warning("Paper overview extraction failed: %s", exc)

        processing_time_ms = int((time.time() - start_time) * 1000)

        metadata = AnalysisMetadata(
            paper_id=paper.paper_id,
            title=paper.title or paper.filename,
            page_count=paper.page_count,
            processing_time_ms=processing_time_ms,
            upload_timestamp=paper.upload_timestamp.isoformat(),
        )

        result = AnalysisResult(
            paper_id=paper.paper_id,
            title=paper.title or paper.filename,
            page_count=paper.page_count,
            word_count=statistics.word_count,
            sentence_count=statistics.sentence_count,
            token_count=statistics.token_count,
            summary=summary,
            keywords=keywords,
            entities=entities,
            pos_distribution=pos_distribution,
            topics=topics,
            top_words=top_words,
            statistics=statistics,
            sections=sections,
            metadata=metadata,
            processing_time_ms=processing_time_ms,
            document_stats=paper.document_stats,
            rich_entities=rich_entities,
            extracted_summary=extracted_summary,
            architecture_analysis=arch_analysis,
            conclusion_analysis=conc_analysis,
            diagrams=extracted_diagrams,
            document_structure=doc_structure,
            findings=findings_list,
            results_and_metrics=metrics_list,
            summary_config={
                "algorithm": "tfidf-diversity",
                "sentence_count": len(extracted_summary.selected_sentences),
                "mode": "auto",
                "sections_covered": extracted_summary.sections_covered,
                "page_ranges_covered": extracted_summary.page_ranges_covered,
            },
            paper_overview=paper_overview,
        )

        # Step 13: Build Paper-Grounded RAG Retrieval Index
        self._update_status(pid, "Building Paper-Grounded RAG Index...", 98)
        try:
            rag_engine.index_paper(paper.paper_id, result, pages_data=pages_data)
        except Exception as exc:
            logger.warning("RAG indexing failed for %s: %s", pid, exc)

        # Finalize and cache
        analysis_store[paper.paper_id] = result
        self._update_status(pid, "Completed", 100, state="Completed")

        # Record in processing history
        if paper.paper_id not in history_store:
            history_store[paper.paper_id] = []
        history_store[paper.paper_id].append(
            {
                "paper_id": paper.paper_id,
                "title": result.title,
                "timestamp": paper.upload_timestamp.isoformat(),
                "word_count": result.word_count,
                "processing_time_ms": processing_time_ms,
                "summary_length": len(extracted_summary.selected_sentences),
            }
        )

        return result


nlp_service = NLPService()
