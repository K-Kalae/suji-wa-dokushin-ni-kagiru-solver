"""Grid detection service using OpenCV."""

import cv2
import numpy as np
from typing import Optional

from app.core.config import settings


def order_points(pts: np.ndarray) -> np.ndarray:
    """Order points in clockwise order: top-left, top-right, bottom-right, bottom-left."""
    rect = np.zeros((4, 2), dtype="float32")
    
    # Sum and difference to determine order
    s = pts.sum(axis=1)
    rect[0] = pts[np.argmin(s)]  # top-left
    rect[2] = pts[np.argmax(s)]  # bottom-right
    
    diff = np.diff(pts, axis=1)
    rect[1] = pts[np.argmin(diff)]  # top-right
    rect[3] = pts[np.argmax(diff)]  # bottom-left
    
    return rect


def find_sudoku_contour(image: np.ndarray) -> Optional[np.ndarray]:
    """
    Find the largest 4-point contour that could be a Sudoku grid.
    
    Args:
        image: Input image as numpy array
        
    Returns:
        Contour points as 4x2 array or None if not found
    """
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Apply Gaussian blur to reduce noise
    blur = cv2.GaussianBlur(gray, (7, 7), 0)
    
    # Apply adaptive threshold to get binary image
    thresh = cv2.adaptiveThreshold(
        blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
    )
    
    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Sort contours by area (largest first)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]
    
    for contour in contours:
        # Approximate the contour to a polygon
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
        
        # If we have 4 points, we have a quadrilateral
        if len(approx) == 4:
            # Reshape to 4x2 array
            return approx.reshape(4, 2)
    
    return None


def four_point_transform(image: np.ndarray, pts: np.ndarray, size: int = 450) -> np.ndarray:
    """
    Apply perspective transform to get a top-down view of the Sudoku grid.
    
    Args:
        image: Input image
        pts: 4 points defining the corners of the grid
        size: Output size (default 450x450)
        
    Returns:
        Warped image as numpy array
    """
    # Order the points
    rect = order_points(pts)
    
    # Define the destination points
    dst = np.array([
        [0, 0],
        [size - 1, 0],
        [size - 1, size - 1],
        [0, size - 1]
    ], dtype="float32")
    
    # Calculate the perspective transform matrix
    M = cv2.getPerspectiveTransform(rect, dst)
    
    # Apply the perspective transform
    warped = cv2.warpPerspective(image, M, (size, size))
    
    return warped


def detect_and_warp_grid(image: np.ndarray) -> tuple[Optional[np.ndarray], Optional[np.ndarray]]:
    """
    Detect Sudoku grid and apply perspective transform.
    
    Args:
        image: Input image
        
    Returns:
        Tuple of (warped_image, contour_points) or (None, None) if not found
    """
    contour = find_sudoku_contour(image)
    
    if contour is None:
        return None, None
    
    warped = four_point_transform(image, contour)
    return warped, contour
