"""Pydantic schemas for puzzle API requests and responses."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.puzzle import PuzzleSource, PuzzleStatus


class PuzzleBase(BaseModel):
    """Base puzzle schema."""
    source: PuzzleSource = Field(default=PuzzleSource.UPLOAD)
    board_initial: list[int] = Field(..., min_length=81, max_length=81)


class PuzzleCreate(PuzzleBase):
    """Schema for creating a puzzle."""
    pass


class PuzzleResponse(PuzzleBase):
    """Schema for puzzle response."""
    id: uuid.UUID
    created_at: datetime
    original_path: Optional[str] = None
    warped_path: Optional[str] = None
    overlay_path: Optional[str] = None
    board_solved: Optional[list[int]] = None
    status: PuzzleStatus
    overlay_url: Optional[str] = None
    warped_url: Optional[str] = None
    timings: Optional[dict] = None
    ocr_conf_stats: Optional[dict] = None
    
    class Config:
        from_attributes = True


class PuzzleListResponse(BaseModel):
    """Schema for puzzle list response."""
    puzzles: list[PuzzleResponse]
    total: int
    page: int
    per_page: int


class PuzzleSolveRequest(BaseModel):
    """Schema for manual puzzle solve request."""
    board: list[int] = Field(..., min_length=81, max_length=81)


class PuzzleSolveResponse(BaseModel):
    """Schema for puzzle solve response."""
    board_solved: list[int]
    is_solvable: bool
    solve_time_ms: float
