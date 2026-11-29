"""Conclusion Service — Phase 6 Enterprise Enhancement.

Orchestrates the ConclusionAnalyzer NLP module and caches results in
conclusion_store. Follows Rule C-02: controllers call services, services
call NLP modules.

Rule C-02: Services orchestrate NLP modules; never called directly from API layer.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

from app.models.conclusion import ConclusionAnalysis
from app.nlp.conclusion_analyzer import ConclusionAnalyzer
from app.store import conclusion_store


class ConclusionService:
    """Orchestrates conclusion analysis and manages result caching."""

    def __init__(self) -> None:
        """Initialize with a single shared ConclusionAnalyzer instance."""
        self._analyzer = ConclusionAnalyzer()

    def analyze(
        self, paper_id: str, text: str, page_count: int = 1
    ) -> ConclusionAnalysis:
        """Run conclusion analysis for a paper, using cache if available.

        Args:
            paper_id: Unique paper UUID.
            text: Full cleaned paper text.
            page_count: Total pages in document.

        Returns:
            ConclusionAnalysis result (may be cached from a prior run).
        """
        if paper_id in conclusion_store:
            return conclusion_store[paper_id]

        result = self._analyzer.analyze(text=text, page_count=page_count)
        conclusion_store[paper_id] = result
        return result

    def invalidate(self, paper_id: str) -> None:
        """Remove cached conclusion analysis for a paper.

        Args:
            paper_id: Unique paper UUID.
        """
        conclusion_store.pop(paper_id, None)


conclusion_service = ConclusionService()
