"""Tests for the Sudoku solver service."""

import pytest
from app.services.solver import solve, solve_with_timing, is_solvable, get_difficulty_estimate


class TestSudokuSolver:
    """Test cases for Sudoku solver functionality."""
    
    def test_solve_valid_puzzle(self):
        """Test solving a valid Sudoku puzzle."""
        # Easy puzzle
        board = [
            5,3,0,0,7,0,0,0,0,
            6,0,0,1,9,5,0,0,0,
            0,9,8,0,0,0,0,6,0,
            8,0,0,0,6,0,0,0,3,
            4,0,0,8,0,3,0,0,1,
            7,0,0,0,2,0,0,0,6,
            0,6,0,0,0,0,2,8,0,
            0,0,0,4,1,9,0,0,5,
            0,0,0,0,8,0,0,7,9
        ]
        
        solution = solve(board)
        assert solution is not None
        assert len(solution) == 81
        assert all(1 <= digit <= 9 for digit in solution if digit != 0)
        
        # Verify solution is valid
        assert self._is_valid_solution(solution)
    
    def test_solve_unsolvable_puzzle(self):
        """Test solving an unsolvable puzzle."""
        # Invalid puzzle with duplicate numbers in first row
        board = [
            5,5,0,0,7,0,0,0,0,  # Duplicate 5s
            6,0,0,1,9,5,0,0,0,
            0,9,8,0,0,0,0,6,0,
            8,0,0,0,6,0,0,0,3,
            4,0,0,8,0,3,0,0,1,
            7,0,0,0,2,0,0,0,6,
            0,6,0,0,0,0,2,8,0,
            0,0,0,4,1,9,0,0,5,
            0,0,0,0,8,0,0,7,9
        ]
        
        solution = solve(board)
        assert solution is None
    
    def test_solve_empty_board(self):
        """Test solving an empty board."""
        board = [0] * 81
        solution = solve(board)
        assert solution is not None
        assert len(solution) == 81
        assert all(1 <= digit <= 9 for digit in solution)
        assert self._is_valid_solution(solution)
    
    def test_solve_completed_board(self):
        """Test solving an already completed board."""
        # Valid completed Sudoku
        board = [
            5,3,4,6,7,8,9,1,2,
            6,7,2,1,9,5,3,4,8,
            1,9,8,3,4,2,5,6,7,
            8,5,9,7,6,1,4,2,3,
            4,2,6,8,5,3,7,9,1,
            7,1,3,9,2,4,8,5,6,
            9,6,1,5,3,7,2,8,4,
            2,8,7,4,1,9,6,3,5,
            3,4,5,2,8,6,1,7,9
        ]
        
        solution = solve(board)
        assert solution is not None
        assert solution == board
    
    def test_solve_with_timing(self):
        """Test solving with timing information."""
        board = [
            5,3,0,0,7,0,0,0,0,
            6,0,0,1,9,5,0,0,0,
            0,9,8,0,0,0,0,6,0,
            8,0,0,0,6,0,0,0,3,
            4,0,0,8,0,3,0,0,1,
            7,0,0,0,2,0,0,0,6,
            0,6,0,0,0,0,2,8,0,
            0,0,0,4,1,9,0,0,5,
            0,0,0,0,8,0,0,7,9
        ]
        
        solution, solve_time = solve_with_timing(board)
        assert solution is not None
        assert solve_time > 0
        assert solve_time < 1000  # Should be very fast
    
    def test_is_solvable(self):
        """Test solvability checking."""
        # Valid puzzle
        valid_board = [
            5,3,0,0,7,0,0,0,0,
            6,0,0,1,9,5,0,0,0,
            0,9,8,0,0,0,0,6,0,
            8,0,0,0,6,0,0,0,3,
            4,0,0,8,0,3,0,0,1,
            7,0,0,0,2,0,0,0,6,
            0,6,0,0,0,0,2,8,0,
            0,0,0,4,1,9,0,0,5,
            0,0,0,0,8,0,0,7,9
        ]
        assert is_solvable(valid_board) is True
        
        # Invalid puzzle
        invalid_board = [
            5,5,0,0,7,0,0,0,0,  # Duplicate 5s
            6,0,0,1,9,5,0,0,0,
            0,9,8,0,0,0,0,6,0,
            8,0,0,0,6,0,0,0,3,
            4,0,0,8,0,3,0,0,1,
            7,0,0,0,2,0,0,0,6,
            0,6,0,0,0,0,2,8,0,
            0,0,0,4,1,9,0,0,5,
            0,0,0,0,8,0,0,7,9
        ]
        assert is_solvable(invalid_board) is False
    
    def test_get_difficulty_estimate(self):
        """Test difficulty estimation."""
        # Easy puzzle (few empty cells)
        easy_board = [0] * 81
        easy_board[:20] = [1,2,3,4,5,6,7,8,9,1,2,3,4,5,6,7,8,9,1,2]
        assert get_difficulty_estimate(easy_board) == "Easy"
        
        # Medium puzzle
        medium_board = [0] * 81
        medium_board[:40] = [1,2,3,4,5,6,7,8,9] * 4 + [1,2,3,4]
        assert get_difficulty_estimate(medium_board) == "Medium"
        
        # Hard puzzle
        hard_board = [0] * 81
        hard_board[:50] = [1,2,3,4,5,6,7,8,9] * 5 + [1,2,3,4,5]
        assert get_difficulty_estimate(hard_board) == "Hard"
        
        # Expert puzzle
        expert_board = [0] * 81
        expert_board[:60] = [1,2,3,4,5,6,7,8,9] * 6 + [1,2,3,4,5,6]
        assert get_difficulty_estimate(expert_board) == "Expert"
    
    def test_invalid_board_length(self):
        """Test handling of invalid board length."""
        with pytest.raises(ValueError):
            solve([1, 2, 3])  # Too short
        
        with pytest.raises(ValueError):
            solve([0] * 100)  # Too long
    
    def _is_valid_solution(self, solution):
        """Helper method to validate a Sudoku solution."""
        # Check rows
        for row in range(9):
            row_digits = solution[row * 9:(row + 1) * 9]
            if len(set(row_digits)) != 9:
                return False
        
        # Check columns
        for col in range(9):
            col_digits = [solution[row * 9 + col] for row in range(9)]
            if len(set(col_digits)) != 9:
                return False
        
        # Check 3x3 boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                box_digits = []
                for row in range(3):
                    for col in range(3):
                        box_digits.append(solution[(box_row + row) * 9 + (box_col + col)])
                if len(set(box_digits)) != 9:
                    return False
        
        return True
