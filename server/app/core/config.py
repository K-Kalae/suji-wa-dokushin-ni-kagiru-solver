"""Configuration settings for the Sudoku solver API."""

import os
from typing import Optional

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = Field(
        default="postgresql+psycopg://sudoku:sudoku@localhost:5432/sudoku",
        description="PostgreSQL database URL"
    )
    
    # Storage
    storage_dir: str = Field(
        default="/app/storage",
        description="Directory for storing uploaded images and generated files"
    )
    
    # OCR
    tesseract_cmd: str = Field(
        default="/usr/bin/tesseract",
        description="Path to tesseract executable"
    )
    use_cnn_fallback: bool = Field(
        default=False,
        description="Whether to use CNN fallback for low-confidence OCR"
    )
    ocr_confidence_threshold: float = Field(
        default=60.0,
        description="Minimum confidence threshold for OCR before using CNN fallback"
    )
    
    # API
    allowed_origins: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        description="Allowed CORS origins"
    )
    
    # App
    debug: bool = Field(
        default=False,
        description="Enable debug mode"
    )
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
