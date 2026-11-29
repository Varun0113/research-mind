"""Visualization API endpoint — Phase 5.

GET /api/visualize/{paper_id}?chart=word_freq|keywords|pos|topics|radar|stats
Returns chart-ready JSON payloads for frontend Recharts and Plotly components.
Rule API-01: Prefix with /api/.
"""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.services.visualization_service import visualization_service
from app.store import analysis_store, comparison_store

router = APIRouter(prefix="/api", tags=["Visualization"])


@router.get("/visualize/{paper_id}")
async def get_chart_visualization_data(
    paper_id: str,
    chart: str = Query(
        "word_freq",
        description="Chart type: word_freq, keywords, pos, topics, radar, stats",
    ),
    limit: Optional[int] = Query(20, ge=1, le=100),
):
    """Retrieve chart-ready JSON data payload for a specific paper and chart type.

    - Validates paper_id against in-memory analysis store.
    - Transforms AnalysisResult data into formatted chart payload.
    """
    if paper_id not in analysis_store:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Paper with ID '{paper_id}' not found in analysis store.",
        )

    analysis = analysis_store[paper_id]

    chart_type = chart.lower().strip()

    if chart_type == "word_freq":
        return {
            "paper_id": paper_id,
            "chart_type": "word_freq",
            "data": visualization_service.get_word_frequency_data(analysis, limit),
        }

    elif chart_type in ("keywords", "keyword_freq"):
        return {
            "paper_id": paper_id,
            "chart_type": "keywords",
            "data": visualization_service.get_keyword_data(analysis, limit),
        }

    elif chart_type == "pos":
        return {
            "paper_id": paper_id,
            "chart_type": "pos",
            "data": visualization_service.get_pos_data(analysis),
        }

    elif chart_type == "topics":
        return {
            "paper_id": paper_id,
            "chart_type": "topics",
            "data": visualization_service.get_topic_data(analysis),
        }

    elif chart_type == "radar":
        # Find active comparison involving this paper
        comparison = None
        for comp in comparison_store.values():
            if comp.paper_1_id == paper_id or comp.paper_2_id == paper_id:
                comparison = comp
                break

        if not comparison:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No comparison result found for paper '{paper_id}'. Run paper comparison first.",
            )

        return {
            "paper_id": paper_id,
            "chart_type": "radar",
            "data": visualization_service.get_similarity_radar_data(comparison),
        }

    elif chart_type in ("stats", "statistics"):
        return {
            "paper_id": paper_id,
            "chart_type": "stats",
            "data": visualization_service.get_statistics_overview(analysis),
        }

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid chart type '{chart}'. Supported types: word_freq, keywords, pos, topics, radar, stats.",
        )
