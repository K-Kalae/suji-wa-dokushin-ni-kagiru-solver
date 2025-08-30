"""OCR service for digit recognition using PyTesseract and optional CNN fallback."""

import logging
import pytesseract
from typing import Tuple

import cv2
import numpy as np

from app.core.config import settings
from app.services.cv_preprocess import enhance_cell_for_ocr, deskew_cell

# Configure pytesseract
pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

# Tesseract configuration for single digit recognition
TESSERACT_CONFIG = "--oem 1 --psm 10 -c tessedit_char_whitelist=0123456789"

logger = logging.getLogger(__name__)


def ocr_cell(cell: np.ndarray) -> Tuple[int, float]:
    """
    Perform OCR on a single cell image.
    
    Args:
        cell: Cell image as numpy array
        
    Returns:
        Tuple of (digit, confidence)
    """
    # Ensure minimum size for OCR
    h, w = cell.shape[:2]
    if h < 20 or w < 20:
        cell = cv2.resize(cell, (28, 28), interpolation=cv2.INTER_AREA)
    
    # Enhance the cell for better OCR
    cell_enhanced = enhance_cell_for_ocr(cell)
    
    # Try deskewing for better recognition
    cell_deskewed = deskew_cell(cell_enhanced)
    
    try:
        # Perform OCR with Tesseract
        data = pytesseract.image_to_data(
            cell_deskewed, 
            output_type=pytesseract.Output.DICT, 
            config=TESSERACT_CONFIG
        )
        
        # Extract text and confidence
        text = ''.join([c for c in data['text'] if c.isdigit()])
        confidences = [float(c) for c in data['conf'] if c != '-1']
        
        if not confidences:
            return 0, 0.0
        
        avg_confidence = sum(confidences) / len(confidences)
        digit = int(text[0]) if text else 0
        
        # If confidence is low and CNN fallback is enabled, try CNN
        if avg_confidence < settings.ocr_confidence_threshold and settings.use_cnn_fallback:
            logger.info(f"Low OCR confidence ({avg_confidence:.2f}), trying CNN fallback")
            cnn_digit, cnn_confidence = cnn_predict(cell_enhanced)
            if cnn_confidence > avg_confidence:
                return cnn_digit, cnn_confidence
        
        return digit, avg_confidence
        
    except Exception as e:
        logger.warning(f"OCR failed for cell: {e}")
        return 0, 0.0


def cnn_predict(cell: np.ndarray) -> Tuple[int, float]:
    """
    Predict digit using CNN fallback (placeholder implementation).
    
    Args:
        cell: Cell image as numpy array
        
    Returns:
        Tuple of (digit, confidence)
    """
    # This is a placeholder implementation
    # In a real implementation, you would load a trained CNN model
    # and perform inference on the cell image
    
    # For now, return a simple heuristic based on pixel density
    # This is not accurate but serves as a placeholder
    
    # Normalize the image
    cell_norm = cell.astype(np.float32) / 255.0
    
    # Simple heuristic: count non-zero pixels in different regions
    # This is not a real CNN but a simple fallback
    h, w = cell_norm.shape
    center_region = cell_norm[h//4:3*h//4, w//4:3*w//4]
    pixel_density = np.sum(center_region > 0.5) / center_region.size
    
    # Very rough mapping of pixel density to digit
    # This is just a placeholder and should be replaced with a real CNN
    if pixel_density < 0.1:
        return 0, 50.0  # Empty cell
    elif pixel_density < 0.2:
        return 1, 60.0
    elif pixel_density < 0.3:
        return 2, 65.0
    elif pixel_density < 0.4:
        return 3, 70.0
    elif pixel_density < 0.5:
        return 4, 75.0
    elif pixel_density < 0.6:
        return 5, 80.0
    elif pixel_density < 0.7:
        return 6, 85.0
    elif pixel_density < 0.8:
        return 7, 90.0
    elif pixel_density < 0.9:
        return 8, 95.0
    else:
        return 9, 100.0


def ocr_board(cells: list[np.ndarray]) -> Tuple[list[int], list[float]]:
    """
    Perform OCR on all 81 cells of a Sudoku board.
    
    Args:
        cells: List of 81 cell images
        
    Returns:
        Tuple of (digits, confidences)
    """
    if len(cells) != 81:
        raise ValueError(f"Expected 81 cells, got {len(cells)}")
    
    digits = []
    confidences = []
    
    for i, cell in enumerate(cells):
        digit, confidence = ocr_cell(cell)
        digits.append(digit)
        confidences.append(confidence)
        
        if i % 9 == 8:  # Log progress every row
            logger.debug(f"OCR progress: {i+1}/81 cells processed")
    
    return digits, confidences


def validate_board(digits: list[int]) -> bool:
    """
    Validate that the OCR result is a valid Sudoku board.
    
    Args:
        digits: List of 81 digits
        
    Returns:
        True if valid, False otherwise
    """
    if len(digits) != 81:
        return False
    
    # Check that all digits are 0-9
    if not all(0 <= d <= 9 for d in digits):
        return False
    
    # Check Sudoku constraints for non-zero digits
    board = np.array(digits).reshape(9, 9)
    
    for i in range(9):
        # Check rows
        row = board[i]
        non_zero = row[row != 0]
        if len(non_zero) != len(set(non_zero)):
            return False
        
        # Check columns
        col = board[:, i]
        non_zero = col[col != 0]
        if len(non_zero) != len(set(non_zero)):
            return False
    
    # Check 3x3 boxes
    for box_row in range(0, 9, 3):
        for box_col in range(0, 9, 3):
            box = board[box_row:box_row+3, box_col:box_col+3]
            non_zero = box[box != 0]
            if len(non_zero) != len(set(non_zero)):
                return False
    
    return True
