"""Tests for the API endpoints."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import io

from app.models import PuzzleStatus, PuzzleSource


class TestPuzzleAPI:
    """Test cases for puzzle API endpoints."""
    
    def test_health_check(self, client: TestClient):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Sudoku Solver API"
        assert "version" in data
        assert "docs" in data
    
    def test_solve_puzzle_valid(self, client: TestClient, sample_sudoku_board, sample_sudoku_solution):
        """Test solving a valid puzzle via API."""
        with patch('app.services.solver.solve_with_timing') as mock_solve:
            mock_solve.return_value = (sample_sudoku_solution, 50.0)
            
            response = client.post("/api/v1/puzzles/solve", json={
                "board": sample_sudoku_board
            })
            
            assert response.status_code == 200
            data = response.json()
            assert data["is_solvable"] is True
            assert data["board_solved"] == sample_sudoku_solution
            assert data["solve_time_ms"] == 50.0
    
    def test_solve_puzzle_unsolvable(self, client: TestClient):
        """Test solving an unsolvable puzzle via API."""
        # Invalid board with duplicate numbers
        invalid_board = [5, 5] + [0] * 79  # Duplicate 5s in first row
        
        with patch('app.services.solver.solve_with_timing') as mock_solve:
            mock_solve.return_value = (None, 10.0)
            
            response = client.post("/api/v1/puzzles/solve", json={
                "board": invalid_board
            })
            
            assert response.status_code == 200
            data = response.json()
            assert data["is_solvable"] is False
            assert data["board_solved"] == []
            assert data["solve_time_ms"] == 10.0
    
    def test_solve_puzzle_invalid_board_length(self, client: TestClient):
        """Test solving puzzle with invalid board length."""
        response = client.post("/api/v1/puzzles/solve", json={
            "board": [1, 2, 3]  # Too short
        })
        
        assert response.status_code == 400
        data = response.json()
        assert "Board must have exactly 81 cells" in data["detail"]
    
    def test_solve_puzzle_invalid_digits(self, client: TestClient):
        """Test solving puzzle with invalid digits."""
        invalid_board = [10] + [0] * 80  # Invalid digit 10
        
        response = client.post("/api/v1/puzzles/solve", json={
            "board": invalid_board
        })
        
        assert response.status_code == 400
        data = response.json()
        assert "All digits must be 0-9" in data["detail"]
    
    @patch('app.services.storage.storage_service')
    @patch('app.services.grid_detect.detect_and_warp_grid')
    @patch('app.services.cv_preprocess.segment_cells')
    @patch('app.services.ocr.ocr_board')
    @patch('app.services.ocr.validate_board')
    @patch('app.services.solver.solve_with_timing')
    @patch('app.services.overlay.create_overlay')
    def test_upload_puzzle_success(
        self, 
        mock_overlay, 
        mock_solve, 
        mock_validate, 
        mock_ocr, 
        mock_segment, 
        mock_detect, 
        mock_storage,
        client: TestClient,
        sample_sudoku_board,
        sample_sudoku_solution
    ):
        """Test successful puzzle upload and processing."""
        # Mock all the processing steps
        mock_detect.return_value = (MagicMock(), MagicMock())
        mock_segment.return_value = [MagicMock()] * 81
        mock_ocr.return_value = (sample_sudoku_board, [80.0] * 81)
        mock_validate.return_value = True
        mock_solve.return_value = (sample_sudoku_solution, 50.0)
        mock_overlay.return_value = b"fake_overlay_data"
        mock_storage.save_uploaded_image.return_value = "/path/to/original.jpg"
        mock_storage.save_warped_image.return_value = "/path/to/warped.png"
        mock_storage.save_overlay_image.return_value = "/path/to/overlay.png"
        mock_storage.get_file_url.return_value = "/api/v1/files/test.png"
        
        # Create a fake image file
        image_data = b"fake_image_data"
        files = {"image": ("test.jpg", io.BytesIO(image_data), "image/jpeg")}
        data = {"source": "upload"}
        
        response = client.post("/api/v1/puzzles/upload", files=files, data=data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["board_initial"] == sample_sudoku_board
        assert data["board_solved"] == sample_sudoku_solution
        assert "overlay_url" in data
        assert "warped_url" in data
        assert "timings" in data
        assert "ocr_conf_stats" in data
    
    def test_upload_puzzle_invalid_file(self, client: TestClient):
        """Test uploading invalid file type."""
        files = {"image": ("test.txt", io.BytesIO(b"not an image"), "text/plain")}
        data = {"source": "upload"}
        
        response = client.post("/api/v1/puzzles/upload", files=files, data=data)
        
        assert response.status_code == 400
        data = response.json()
        assert "File must be an image" in data["detail"]
    
    @patch('app.services.grid_detect.detect_and_warp_grid')
    def test_upload_puzzle_no_grid_detected(self, mock_detect, client: TestClient):
        """Test uploading image where no Sudoku grid is detected."""
        mock_detect.return_value = (None, None)
        
        image_data = b"fake_image_data"
        files = {"image": ("test.jpg", io.BytesIO(image_data), "image/jpeg")}
        data = {"source": "upload"}
        
        response = client.post("/api/v1/puzzles/upload", files=files, data=data)
        
        assert response.status_code == 400
        data = response.json()
        assert "Could not detect Sudoku grid" in data["detail"]
    
    def test_get_puzzle_not_found(self, client: TestClient):
        """Test getting a non-existent puzzle."""
        response = client.get("/api/v1/puzzles/00000000-0000-0000-0000-000000000000")
        
        assert response.status_code == 404
        data = response.json()
        assert "Puzzle not found" in data["detail"]
    
    def test_list_puzzles_empty(self, client: TestClient):
        """Test listing puzzles when none exist."""
        response = client.get("/api/v1/puzzles/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["puzzles"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["per_page"] == 10
    
    def test_list_puzzles_with_pagination(self, client: TestClient):
        """Test listing puzzles with pagination parameters."""
        response = client.get("/api/v1/puzzles/?page=2&per_page=5")
        
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 2
        assert data["per_page"] == 5
