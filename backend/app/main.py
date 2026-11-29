"""FastAPI application entry point — ResearchMind NLP Studio.

Phase 1 deliverable: app setup, CORS, health check, lifespan.
Phase 2 addition: register upload router.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.analysis import router as analysis_router
from app.api.chat import router as chat_router
from app.api.comparison import router as comparison_router
from app.api.export import router as export_router
from app.api.upload import router as upload_router
from app.api.visualization import router as visualization_router
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create required storage directories on startup."""
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    (settings.upload_dir / "diagrams").mkdir(parents=True, exist_ok=True)
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan,
)

# CORS configuration — origins from settings (Rule API-05)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(upload_router)
app.include_router(analysis_router)
app.include_router(comparison_router)
app.include_router(chat_router)
app.include_router(export_router)
app.include_router(visualization_router)

# Mount static directory for uploaded diagram images
app.mount("/uploads", StaticFiles(directory=str(settings.upload_dir)), name="uploads")


@app.get("/api/health")
async def health_check():
    """Return service health status."""
    return {"status": "ok"}


@app.get("/api/diagrams/{filename}", summary="Serve extracted diagram PNG artifact")
async def get_diagram_image(filename: str) -> Response:
    """Serve extracted diagram image file directly as PNG response."""
    safe_name = Path(filename).name
    diagram_path = settings.upload_dir / "diagrams" / safe_name
    if not diagram_path.exists() or not diagram_path.is_file():
        raise HTTPException(status_code=404, detail="Diagram image not found.")
    return Response(content=diagram_path.read_bytes(), media_type="image/png")
