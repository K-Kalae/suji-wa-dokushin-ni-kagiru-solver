"""Puzzle API routes."""

import json
import logging
import time
import uuid
from typing import List

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

import cv2
import numpy as np

from app.core.database import get_db
from app.models import Puzzle, PuzzleSource, PuzzleStatus, Attempt, OCREngine
from app.schemas import (
    PuzzleResponse, PuzzleListResponse, PuzzleSolveRequest, PuzzleSolveResponse
)
from app.services.grid_detect import detect_and_warp_grid
from app.services.cv_preprocess import segment_cells
from app.services.ocr import ocr_board, validate_board
from app.services.solver import solve_with_timing
from app.services.overlay import create_overlay, create_warped_image
from app.services.storage import storage_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", response_model=PuzzleResponse)
async def upload_puzzle(
    image: UploadFile = File(..., description="Sudoku image file"),
    source: str = Form(PuzzleSource.UPLOAD, description="Source of the puzzle"),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a Sudoku image for processing and solving.
    
    This endpoint:
    1. Saves the uploaded image
    2. Detects and warps the Sudoku grid
    3. Segments the grid into individual cells
    4. Performs OCR on each cell
    5. Solves the puzzle
    6. Generates overlay images
    7. Saves everything to the database
    """
    start_time = time.time()
    timings = {}
    
    try:
        # Validate file type
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image data
        image_data = await image.read()
        
        # Save uploaded image
        original_path = storage_service.save_uploaded_image(image_data, image.filename)
        timings['save_upload'] = (time.time() - start_time) * 1000
        
        # Load image for processing
        image_array = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)
        if image_array is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Detect and warp grid
        grid_start = time.time()
        warped_image, contour = detect_and_warp_grid(image_array)
        if warped_image is None:
            raise HTTPException(status_code=400, detail="Could not detect Sudoku grid")
        timings['grid_detection'] = (time.time() - grid_start) * 1000
        
        # Save warped image
        puzzle_id = str(uuid.uuid4())
        warped_path = storage_service.save_warped_image(warped_image, puzzle_id)
        
        # Segment cells
        cell_start = time.time()
        cells = segment_cells(warped_image)
        timings['cell_segmentation'] = (time.time() - cell_start) * 1000
        
        # Perform OCR
        ocr_start = time.time()
        digits, confidences = ocr_board(cells)
        timings['ocr'] = (time.time() - ocr_start) * 1000
        
        # Validate board
        if not validate_board(digits):
            raise HTTPException(status_code=400, detail="Invalid Sudoku board detected")
        
        # Solve puzzle
        solve_start = time.time()
        solution, solve_time = solve_with_timing(digits)
        timings['solve'] = solve_time
        
        if solution is None:
            raise HTTPException(status_code=400, detail="Puzzle is unsolvable")
        
        # Generate overlay
        overlay_start = time.time()
        overlay_data = create_overlay(warped_image, digits, solution)
        overlay_path = storage_service.save_overlay_image(overlay_data, puzzle_id)
        timings['overlay_generation'] = (time.time() - overlay_start) * 1000
        
        # Calculate OCR confidence statistics
        ocr_conf_stats = {
            'average': sum(confidences) / len(confidences),
            'min': min(confidences),
            'max': max(confidences),
            'low_confidence_cells': sum(1 for c in confidences if c < 60)
        }
        
        # Create puzzle record
        puzzle = Puzzle(
            id=uuid.UUID(puzzle_id),
            source=PuzzleSource(source),
            original_path=original_path,
            warped_path=warped_path,
            overlay_path=overlay_path,
            board_initial=','.join(map(str, digits)),
            board_solved=','.join(map(str, solution)),
            status=PuzzleStatus.SUCCESS
        )
        
        db.add(puzzle)
        
        # Create attempt record
        attempt = Attempt(
            puzzle_id=puzzle.id,
            ocr_engine=OCREngine.TESSERACT,
            ocr_avg_conf=ocr_conf_stats['average'],
            timings_json=json.dumps(timings),
            notes=f"Uploaded file: {image.filename}"
        )
        
        db.add(attempt)
        await db.commit()
        await db.refresh(puzzle)
        
        # Prepare response
        total_time = (time.time() - start_time) * 1000
        timings['total'] = total_time
        
        response = PuzzleResponse(
            id=puzzle.id,
            created_at=puzzle.created_at,
            source=puzzle.source,
            original_path=puzzle.original_path,
            warped_path=puzzle.warped_path,
            overlay_path=puzzle.overlay_path,
            board_initial=digits,
            board_solved=solution,
            status=puzzle.status,
            overlay_url=storage_service.get_file_url(overlay_path),
            warped_url=storage_service.get_file_url(warped_path),
            timings=timings,
            ocr_conf_stats=ocr_conf_stats
        )
        
        logger.info(f"Successfully processed puzzle {puzzle_id} in {total_time:.2f}ms")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing puzzle: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/solve", response_model=PuzzleSolveResponse)
async def solve_puzzle(
    request: PuzzleSolveRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Solve a Sudoku puzzle from manual input.
    """
    try:
        # Validate board
        if len(request.board) != 81:
            raise HTTPException(status_code=400, detail="Board must have exactly 81 cells")
        
        if not all(0 <= digit <= 9 for digit in request.board):
            raise HTTPException(status_code=400, detail="All digits must be 0-9")
        
        # Solve puzzle
        solution, solve_time = solve_with_timing(request.board)
        
        if solution is None:
            return PuzzleSolveResponse(
                board_solved=[],
                is_solvable=False,
                solve_time_ms=solve_time
            )
        
        return PuzzleSolveResponse(
            board_solved=solution,
            is_solvable=True,
            solve_time_ms=solve_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error solving puzzle: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{puzzle_id}", response_model=PuzzleResponse)
async def get_puzzle(
    puzzle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific puzzle by ID.
    """
    try:
        result = await db.execute(
            select(Puzzle).where(Puzzle.id == puzzle_id)
        )
        puzzle = result.scalar_one_or_none()
        
        if puzzle is None:
            raise HTTPException(status_code=404, detail="Puzzle not found")
        
        # Convert board strings to lists
        board_initial = [int(x) for x in puzzle.board_initial.split(',')]
        board_solved = [int(x) for x in puzzle.board_solved.split(',')] if puzzle.board_solved else None
        
        return PuzzleResponse(
            id=puzzle.id,
            created_at=puzzle.created_at,
            source=puzzle.source,
            original_path=puzzle.original_path,
            warped_path=puzzle.warped_path,
            overlay_path=puzzle.overlay_path,
            board_initial=board_initial,
            board_solved=board_solved,
            status=puzzle.status,
            overlay_url=storage_service.get_file_url(puzzle.overlay_path) if puzzle.overlay_path else None,
            warped_url=storage_service.get_file_url(puzzle.warped_path) if puzzle.warped_path else None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving puzzle {puzzle_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/", response_model=PuzzleListResponse)
async def list_puzzles(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """
    List puzzles with pagination.
    """
    try:
        offset = (page - 1) * per_page
        
        # Get total count
        count_result = await db.execute(select(Puzzle))
        total = len(count_result.scalars().all())
        
        # Get puzzles for current page
        result = await db.execute(
            select(Puzzle)
            .order_by(desc(Puzzle.created_at))
            .offset(offset)
            .limit(per_page)
        )
        puzzles = result.scalars().all()
        
        # Convert to response format
        puzzle_responses = []
        for puzzle in puzzles:
            board_initial = [int(x) for x in puzzle.board_initial.split(',')]
            board_solved = [int(x) for x in puzzle.board_solved.split(',')] if puzzle.board_solved else None
            
            puzzle_responses.append(PuzzleResponse(
                id=puzzle.id,
                created_at=puzzle.created_at,
                source=puzzle.source,
                original_path=puzzle.original_path,
                warped_path=puzzle.warped_path,
                overlay_path=puzzle.overlay_path,
                board_initial=board_initial,
                board_solved=board_solved,
                status=puzzle.status,
                overlay_url=storage_service.get_file_url(puzzle.overlay_path) if puzzle.overlay_path else None,
                warped_url=storage_service.get_file_url(puzzle.warped_path) if puzzle.warped_path else None
            ))
        
        return PuzzleListResponse(
            puzzles=puzzle_responses,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except Exception as e:
        logger.error(f"Error listing puzzles: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{puzzle_id}/overlay.png")
async def get_overlay_image(puzzle_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """
    Get the overlay image for a puzzle.
    """
    try:
        result = await db.execute(
            select(Puzzle).where(Puzzle.id == puzzle_id)
        )
        puzzle = result.scalar_one_or_none()
        
        if puzzle is None:
            raise HTTPException(status_code=404, detail="Puzzle not found")
        
        if not puzzle.overlay_path:
            raise HTTPException(status_code=404, detail="Overlay image not found")
        
        return FileResponse(
            puzzle.overlay_path,
            media_type="image/png",
            filename=f"overlay_{puzzle_id}.png"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving overlay image for puzzle {puzzle_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{puzzle_id}/warped.png")
async def get_warped_image(puzzle_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """
    Get the warped image for a puzzle.
    """
    try:
        result = await db.execute(
            select(Puzzle).where(Puzzle.id == puzzle_id)
        )
        puzzle = result.scalar_one_or_none()
        
        if puzzle is None:
            raise HTTPException(status_code=404, detail="Puzzle not found")
        
        if not puzzle.warped_path:
            raise HTTPException(status_code=404, detail="Warped image not found")
        
        return FileResponse(
            puzzle.warped_path,
            media_type="image/png",
            filename=f"warped_{puzzle_id}.png"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving warped image for puzzle {puzzle_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
