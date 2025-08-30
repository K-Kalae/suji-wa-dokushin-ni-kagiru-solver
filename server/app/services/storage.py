"""Storage service for managing file uploads and generated images."""

import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional
import logging

import cv2
import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)


class StorageService:
    """Service for managing file storage."""
    
    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir or settings.storage_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.original_dir = self.base_dir / "original"
        self.warped_dir = self.base_dir / "warped"
        self.overlay_dir = self.base_dir / "overlay"
        
        for directory in [self.original_dir, self.warped_dir, self.overlay_dir]:
            directory.mkdir(exist_ok=True)
    
    def save_uploaded_image(self, image_data: bytes, filename: str) -> str:
        """
        Save an uploaded image.
        
        Args:
            image_data: Image data as bytes
            filename: Original filename
            
        Returns:
            Path to saved file
        """
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        extension = Path(filename).suffix.lower()
        
        if extension not in ['.jpg', '.jpeg', '.png', '.bmp']:
            extension = '.jpg'  # Default to jpg
        
        new_filename = f"{timestamp}_{unique_id}{extension}"
        file_path = self.original_dir / new_filename
        
        # Save the file
        with open(file_path, 'wb') as f:
            f.write(image_data)
        
        logger.info(f"Saved uploaded image: {file_path}")
        return str(file_path)
    
    def save_warped_image(self, image: np.ndarray, puzzle_id: str) -> str:
        """
        Save a warped Sudoku image.
        
        Args:
            image: Warped image as numpy array
            puzzle_id: Puzzle ID for filename
            
        Returns:
            Path to saved file
        """
        filename = f"warped_{puzzle_id}.png"
        file_path = self.warped_dir / filename
        
        # Convert to RGB if needed
        if len(image.shape) == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        # Save using PIL for better format support
        from PIL import Image
        pil_image = Image.fromarray(image_rgb)
        pil_image.save(file_path)
        
        logger.info(f"Saved warped image: {file_path}")
        return str(file_path)
    
    def save_overlay_image(self, overlay_data: bytes, puzzle_id: str) -> str:
        """
        Save an overlay image.
        
        Args:
            overlay_data: Overlay image data as bytes
            puzzle_id: Puzzle ID for filename
            
        Returns:
            Path to saved file
        """
        filename = f"overlay_{puzzle_id}.png"
        file_path = self.overlay_dir / filename
        
        with open(file_path, 'wb') as f:
            f.write(overlay_data)
        
        logger.info(f"Saved overlay image: {file_path}")
        return str(file_path)
    
    def load_image(self, file_path: str) -> Optional[np.ndarray]:
        """
        Load an image from file.
        
        Args:
            file_path: Path to image file
            
        Returns:
            Image as numpy array or None if failed
        """
        try:
            if not os.path.exists(file_path):
                logger.warning(f"Image file not found: {file_path}")
                return None
            
            image = cv2.imread(file_path)
            if image is None:
                logger.error(f"Failed to load image: {file_path}")
                return None
            
            return image
            
        except Exception as e:
            logger.error(f"Error loading image {file_path}: {e}")
            return None
    
    def get_file_url(self, file_path: str, base_url: str = "/api/v1/files") -> str:
        """
        Get URL for a file.
        
        Args:
            file_path: Path to file
            base_url: Base URL for file serving
            
        Returns:
            URL for the file
        """
        if not file_path:
            return ""
        
        # Extract filename from path
        filename = Path(file_path).name
        return f"{base_url}/{filename}"
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file.
        
        Args:
            file_path: Path to file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted file: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {e}")
            return False
    
    def cleanup_old_files(self, max_age_hours: int = 24) -> int:
        """
        Clean up old files.
        
        Args:
            max_age_hours: Maximum age in hours
            
        Returns:
            Number of files deleted
        """
        import time
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        deleted_count = 0
        
        for directory in [self.original_dir, self.warped_dir, self.overlay_dir]:
            for file_path in directory.iterdir():
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > max_age_seconds:
                        if self.delete_file(str(file_path)):
                            deleted_count += 1
        
        logger.info(f"Cleaned up {deleted_count} old files")
        return deleted_count
    
    def get_storage_stats(self) -> dict:
        """
        Get storage statistics.
        
        Returns:
            Dictionary with storage statistics
        """
        stats = {
            'total_files': 0,
            'total_size_bytes': 0,
            'original_files': 0,
            'warped_files': 0,
            'overlay_files': 0
        }
        
        for directory, key in [
            (self.original_dir, 'original_files'),
            (self.warped_dir, 'warped_files'),
            (self.overlay_dir, 'overlay_files')
        ]:
            for file_path in directory.iterdir():
                if file_path.is_file():
                    stats[key] += 1
                    stats['total_files'] += 1
                    stats['total_size_bytes'] += file_path.stat().st_size
        
        return stats


# Global storage service instance
storage_service = StorageService()
