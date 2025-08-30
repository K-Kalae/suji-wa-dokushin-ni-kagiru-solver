"""Puzzle model for storing Sudoku puzzles and solutions."""

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, Enum as SQLEnum, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class PuzzleSource(str, Enum):
    """Source of the puzzle."""
    UPLOAD = "upload"
    MANUAL = "manual"


class PuzzleStatus(str, Enum):
    """Status of puzzle processing."""
    SUCCESS = "success"
    FAIL = "fail"
    PROCESSING = "processing"


class Puzzle(Base):
    """Puzzle model for storing Sudoku puzzles and solutions."""
    
    __tablename__ = "puzzles"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    source: Mapped[PuzzleSource] = mapped_column(
        SQLEnum(PuzzleSource),
        nullable=False,
        default=PuzzleSource.UPLOAD
    )
    original_path: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True
    )
    warped_path: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True
    )
    overlay_path: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True
    )
    board_initial: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="81 comma-separated integers representing initial board"
    )
    board_solved: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="81 comma-separated integers representing solved board"
    )
    status: Mapped[PuzzleStatus] = mapped_column(
        SQLEnum(PuzzleStatus),
        nullable=False,
        default=PuzzleStatus.PROCESSING
    )
    
    # Relationships
    attempts: Mapped[list["Attempt"]] = relationship(
        "Attempt",
        back_populates="puzzle",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Puzzle(id={self.id}, status={self.status})>"
