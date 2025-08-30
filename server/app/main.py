"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.database import init_db, close_db
from app.api.v1.routes_puzzles import router as puzzles_router

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Sudoku Solver API...")
    await init_db()
    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Sudoku Solver API...")
    await close_db()
    logger.info("Database connections closed")


# Create FastAPI app
app = FastAPI(
    title="Sudoku Solver API",
    description="A full-stack Sudoku solving web application with OCR and image processing",
    version="1.0.0",
    lifespan=lifespan,
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving images
app.mount("/api/v1/files", StaticFiles(directory=settings.storage_dir), name="files")

# Include API routes
app.include_router(puzzles_router, prefix="/api/v1/puzzles", tags=["puzzles"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Sudoku Solver API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z"
    }


@app.get("/api/v1/files/{filename}")
async def serve_file(filename: str):
    """Serve files from storage directory."""
    import os
    from pathlib import Path
    
    file_path = Path(settings.storage_dir) / filename
    
    # Security check: ensure file is within storage directory
    try:
        file_path = file_path.resolve()
        storage_path = Path(settings.storage_dir).resolve()
        if not str(file_path).startswith(str(storage_path)):
            return {"error": "Access denied"}
    except Exception:
        return {"error": "Invalid file path"}
    
    if not file_path.exists():
        return {"error": "File not found"}
    
    return FileResponse(
        file_path,
        media_type="image/png",
        filename=filename
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
