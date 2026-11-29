"""Architecture Service — Phase 6 Enterprise Enhancement.

Orchestrates the ArchitectureAnalyzer NLP module and caches results in
architecture_store. Follows Rule C-02: controllers call services, services
call NLP modules.

Rule C-02: Services orchestrate NLP modules; never called directly from API layer.
Rule PY-01: Full type annotations.
Rule PY-02: Google-style docstrings.
"""

from app.models.architecture import ArchitectureAnalysis
from app.nlp.architecture_analyzer import ArchitectureAnalyzer
from app.store import architecture_store


class ArchitectureService:
    """Orchestrates architecture analysis and manages result caching."""

    def __init__(self) -> None:
        """Initialize with a single shared ArchitectureAnalyzer instance."""
        self._analyzer = ArchitectureAnalyzer()

    def analyze(
        self, paper_id: str, text: str, page_count: int = 1
    ) -> ArchitectureAnalysis:
        """Run architecture analysis for a paper, using cache if available.

        Args:
            paper_id: Unique paper UUID.
            text: Full cleaned paper text.
            page_count: Total pages in document.

        Returns:
            ArchitectureAnalysis result (may be cached from a prior run).
        """
        if paper_id in architecture_store:
            return architecture_store[paper_id]

        result = self._analyzer.analyze(text=text, page_count=page_count)
        architecture_store[paper_id] = result
        return result

    def invalidate(self, paper_id: str) -> None:
        """Remove cached architecture analysis for a paper.

        Args:
            paper_id: Unique paper UUID.
        """
        architecture_store.pop(paper_id, None)


architecture_service = ArchitectureService()
