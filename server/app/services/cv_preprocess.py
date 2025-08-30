"""Computer vision preprocessing service for Sudoku image processing."""

import cv2
import numpy as np
from typing import List


def preprocess_for_grid(image: np.ndarray) -> np.ndarray:
    """
    Preprocess image for grid detection.
    
    Args:
        image: Input image
        
    Returns:
        Preprocessed image
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Apply Gaussian blur to reduce noise
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Apply adaptive threshold
    thresh = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
    )
    
    # Apply morphological operations to clean up the image
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    
    return cleaned


def remove_grid_lines(cell: np.ndarray) -> np.ndarray:
    """
    Remove grid lines from a cell image.
    
    Args:
        cell: Cell image
        
    Returns:
        Cell image with grid lines removed
    """
    # Create a copy to avoid modifying the original
    cell_clean = cell.copy()
    
    # Find horizontal lines
    horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (cell.shape[1] // 3, 1))
    horizontal_lines = cv2.morphologyEx(cell, cv2.MORPH_OPEN, horizontal_kernel)
    
    # Find vertical lines
    vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, cell.shape[0] // 3))
    vertical_lines = cv2.morphologyEx(cell, cv2.MORPH_OPEN, vertical_kernel)
    
    # Combine horizontal and vertical lines
    grid_lines = cv2.add(horizontal_lines, vertical_lines)
    
    # Remove grid lines from the original image
    cell_clean = cv2.subtract(cell_clean, grid_lines)
    
    # Clean up any remaining noise
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    cell_clean = cv2.morphologyEx(cell_clean, cv2.MORPH_CLOSE, kernel)
    
    return cell_clean


def segment_cells(warped: np.ndarray) -> List[np.ndarray]:
    """
    Segment the warped Sudoku image into 81 individual cells.
    
    Args:
        warped: Warped Sudoku image (450x450)
        
    Returns:
        List of 81 cell images
    """
    # Convert to grayscale if needed
    if len(warped.shape) == 3:
        gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    else:
        gray = warped.copy()
    
    # Apply adaptive threshold
    thresh = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
    )
    
    cells = []
    step = warped.shape[0] // 9  # Should be 50 for 450x450 image
    
    for row in range(9):
        for col in range(9):
            # Extract cell
            cell = thresh[row * step:(row + 1) * step, col * step:(col + 1) * step]
            
            # Remove grid lines
            cell_clean = remove_grid_lines(cell)
            
            # Add padding to ensure consistent size
            cell_padded = cv2.copyMakeBorder(
                cell_clean, 5, 5, 5, 5, cv2.BORDER_CONSTANT, value=0
            )
            
            # Resize to standard size (28x28 for OCR)
            cell_resized = cv2.resize(cell_padded, (28, 28), interpolation=cv2.INTER_AREA)
            
            cells.append(cell_resized)
    
    return cells


def enhance_cell_for_ocr(cell: np.ndarray) -> np.ndarray:
    """
    Enhance a cell image for better OCR recognition.
    
    Args:
        cell: Cell image
        
    Returns:
        Enhanced cell image
    """
    # Ensure the image is the right size
    if cell.shape != (28, 28):
        cell = cv2.resize(cell, (28, 28), interpolation=cv2.INTER_AREA)
    
    # Invert the image (Tesseract expects white background, black text)
    cell_inverted = cv2.bitwise_not(cell)
    
    # Apply slight blur to smooth edges
    cell_blurred = cv2.GaussianBlur(cell_inverted, (3, 3), 0)
    
    # Apply threshold to ensure binary image
    _, cell_thresh = cv2.threshold(cell_blurred, 127, 255, cv2.THRESH_BINARY)
    
    return cell_thresh


def deskew_cell(cell: np.ndarray) -> np.ndarray:
    """
    Deskew a cell image to straighten the digit.
    
    Args:
        cell: Cell image
        
    Returns:
        Deskewed cell image
    """
    # Find contours
    contours, _ = cv2.findContours(cell, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return cell
    
    # Find the largest contour (the digit)
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Get the bounding rectangle
    x, y, w, h = cv2.boundingRect(largest_contour)
    
    # If the digit is too small, return original
    if w < 5 or h < 5:
        return cell
    
    # Extract the digit region
    digit_region = cell[y:y + h, x:x + w]
    
    # Resize to standard size
    digit_resized = cv2.resize(digit_region, (20, 20), interpolation=cv2.INTER_AREA)
    
    # Add padding to center the digit
    digit_centered = cv2.copyMakeBorder(
        digit_resized, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=0
    )
    
    return digit_centered
