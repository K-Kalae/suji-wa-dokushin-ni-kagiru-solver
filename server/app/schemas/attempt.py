"""Pydantic schemas for attempt tracking."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.attempt import OCREngine


class AttemptBase(BaseModel):
    """Base attempt schema."""
    ocr_engine: OCREngine = Field(default=OCREngine.TESSERACT)
    ocr_avg_conf: Optional[float] = None
    timings_json: Optional[str] = None
    notes: Optional[str] = None


class AttemptCreate(AttemptBase):
    """Schema for creating an attempt."""
    puzzle_id: uuid.UUID


class AttemptResponse(AttemptBase):
    """Schema for attempt response."""
    id: uuid.UUID
    puzzle_id: uuid.UUID
    created_at: datetime
    
    class Config:
        from_attributes = True
