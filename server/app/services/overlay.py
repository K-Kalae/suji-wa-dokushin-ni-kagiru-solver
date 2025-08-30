"""Overlay service for generating solution overlays and warped images."""

import cv2
import numpy as np
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont
import io


def create_overlay(
    warped_image: np.ndarray,
    board_initial: list[int],
    board_solved: list[int],
    cell_size: int = 50
) -> bytes:
    """
    Create an overlay image showing the solved digits.
    
    Args:
        warped_image: Warped Sudoku image
        board_initial: Initial board (81 integers)
        board_solved: Solved board (81 integers)
        cell_size: Size of each cell in pixels
        
    Returns:
        PNG image as bytes
    """
    # Convert OpenCV image to PIL
    if len(warped_image.shape) == 3:
        # BGR to RGB
        warped_rgb = cv2.cvtColor(warped_image, cv2.COLOR_BGR2RGB)
    else:
        # Grayscale to RGB
        warped_rgb = cv2.cvtColor(warped_image, cv2.COLOR_GRAY2RGB)
    
    # Create PIL image
    pil_image = Image.fromarray(warped_rgb)
    
    # Create overlay image with transparency
    overlay = Image.new('RGBA', pil_image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Try to load a font, fall back to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", cell_size // 2)
    except:
        font = ImageFont.load_default()
    
    # Draw solved digits
    for i in range(81):
        row = i // 9
        col = i % 9
        
        initial_digit = board_initial[i]
        solved_digit = board_solved[i]
        
        # Only draw solved digits where initial was empty (0)
        if initial_digit == 0 and solved_digit != 0:
            # Calculate position
            x = col * cell_size + cell_size // 2
            y = row * cell_size + cell_size // 2
            
            # Draw digit in green
            text = str(solved_digit)
            bbox = draw.textbbox((x, y), text, font=font, anchor="mm")
            
            # Draw background circle
            circle_radius = cell_size // 3
            draw.ellipse(
                [x - circle_radius, y - circle_radius, 
                 x + circle_radius, y + circle_radius],
                fill=(0, 255, 0, 180),  # Green with transparency
                outline=(0, 200, 0, 255)
            )
            
            # Draw text
            draw.text(
                (x, y), text, 
                fill=(255, 255, 255, 255),  # White text
                font=font, 
                anchor="mm"
            )
    
    # Combine original image with overlay
    result = Image.alpha_composite(pil_image.convert('RGBA'), overlay)
    
    # Convert to bytes
    buffer = io.BytesIO()
    result.save(buffer, format='PNG')
    return buffer.getvalue()


def create_warped_image(warped_image: np.ndarray) -> bytes:
    """
    Create a warped image for debugging.
    
    Args:
        warped_image: Warped Sudoku image
        
    Returns:
        PNG image as bytes
    """
    # Convert to RGB if needed
    if len(warped_image.shape) == 3:
        warped_rgb = cv2.cvtColor(warped_image, cv2.COLOR_BGR2RGB)
    else:
        warped_rgb = cv2.cvtColor(warped_image, cv2.COLOR_GRAY2RGB)
    
    # Convert to PIL and save
    pil_image = Image.fromarray(warped_rgb)
    buffer = io.BytesIO()
    pil_image.save(buffer, format='PNG')
    return buffer.getvalue()


def create_grid_overlay(
    board_initial: list[int],
    board_solved: list[int],
    cell_size: int = 50,
    grid_size: int = 450
) -> bytes:
    """
    Create a clean grid overlay without background image.
    
    Args:
        board_initial: Initial board (81 integers)
        board_solved: Solved board (81 integers)
        cell_size: Size of each cell in pixels
        grid_size: Total grid size in pixels
        
    Returns:
        PNG image as bytes
    """
    # Create blank image
    image = Image.new('RGB', (grid_size, grid_size), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    
    # Try to load a font
    try:
        font = ImageFont.truetype("arial.ttf", cell_size // 2)
    except:
        font = ImageFont.load_default()
    
    # Draw grid lines
    for i in range(10):
        # Vertical lines
        x = i * cell_size
        color = (0, 0, 0) if i % 3 == 0 else (128, 128, 128)
        width = 3 if i % 3 == 0 else 1
        draw.line([(x, 0), (x, grid_size)], fill=color, width=width)
        
        # Horizontal lines
        y = i * cell_size
        draw.line([(0, y), (grid_size, y)], fill=color, width=width)
    
    # Draw digits
    for i in range(81):
        row = i // 9
        col = i % 9
        
        initial_digit = board_initial[i]
        solved_digit = board_solved[i]
        
        x = col * cell_size + cell_size // 2
        y = row * cell_size + cell_size // 2
        
        if initial_digit != 0:
            # Draw initial digits in black
            text = str(initial_digit)
            draw.text(
                (x, y), text,
                fill=(0, 0, 0),
                font=font,
                anchor="mm"
            )
        elif solved_digit != 0:
            # Draw solved digits in green
            text = str(solved_digit)
            draw.text(
                (x, y), text,
                fill=(0, 128, 0),
                font=font,
                anchor="mm"
            )
    
    # Convert to bytes
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return buffer.getvalue()


def create_confidence_heatmap(
    confidences: list[float],
    cell_size: int = 50,
    grid_size: int = 450
) -> bytes:
    """
    Create a confidence heatmap visualization.
    
    Args:
        confidences: List of 81 confidence values
        cell_size: Size of each cell in pixels
        grid_size: Total grid size in pixels
        
    Returns:
        PNG image as bytes
    """
    # Create blank image
    image = Image.new('RGB', (grid_size, grid_size), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    
    # Draw grid lines
    for i in range(10):
        x = i * cell_size
        color = (0, 0, 0) if i % 3 == 0 else (128, 128, 128)
        width = 3 if i % 3 == 0 else 1
        draw.line([(x, 0), (x, grid_size)], fill=color, width=width)
        
        y = i * cell_size
        draw.line([(0, y), (grid_size, y)], fill=color, width=width)
    
    # Draw confidence heatmap
    for i in range(81):
        row = i // 9
        col = i % 9
        
        confidence = confidences[i]
        
        # Color based on confidence (green = high, red = low)
        if confidence > 80:
            color = (0, 255, 0)  # Green
        elif confidence > 60:
            color = (255, 255, 0)  # Yellow
        elif confidence > 40:
            color = (255, 165, 0)  # Orange
        else:
            color = (255, 0, 0)  # Red
        
        # Draw colored rectangle
        x1 = col * cell_size
        y1 = row * cell_size
        x2 = x1 + cell_size
        y2 = y1 + cell_size
        
        draw.rectangle([x1, y1, x2, y2], fill=color, outline=(0, 0, 0))
        
        # Draw confidence value
        text = f"{confidence:.0f}%"
        text_x = x1 + cell_size // 2
        text_y = y1 + cell_size // 2
        
        # Use white text for better contrast
        draw.text(
            (text_x, text_y), text,
            fill=(255, 255, 255),
            anchor="mm"
        )
    
    # Convert to bytes
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    return buffer.getvalue()
