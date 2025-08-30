"""Attempt model for tracking OCR and processing attempts."""

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, Enum as SQLEnum, Float, String, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class OCREngine(str, Enum):
    """OCR engine used for digit recognition."""
    TESSERACT = "tesseract"
    CNN = "cnn"


class Attempt(Base):
    """Attempt model for tracking OCR and processing attempts."""
    
    __tablename__ = "attempts"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    puzzle_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("puzzles.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    ocr_engine: Mapped[OCREngine] = mapped_column(
        SQLEnum(OCREngine),
        nullable=False,
        default=OCREngine.TESSERACT
    )
    ocr_avg_conf: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True
    )
    timings_json: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="JSON string with timing breakdown"
    )
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    puzzle: Mapped["Puzzle"] = relationship(
        "Puzzle",
        back_populates="attempts"
    )
    
    def __repr__(self) -> str:
        return f"<Attempt(id={self.id}, puzzle_id={self.puzzle_id}, engine={self.ocr_engine})>"
