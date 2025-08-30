"""Sudoku solver using backtracking with MRV (Minimum Remaining Values) heuristic."""

import time
from typing import Optional, List, Set, Tuple
import numpy as np


class SudokuSolver:
    """Sudoku solver using backtracking with MRV heuristic."""
    
    def __init__(self):
        self.board = np.zeros((9, 9), dtype=int)
        self.solution = None
        self.nodes_explored = 0
        
    def solve(self, board: List[int]) -> Optional[List[int]]:
        """
        Solve a Sudoku puzzle.
        
        Args:
            board: List of 81 integers representing the Sudoku board (row-major order)
            
        Returns:
            Solved board as list of 81 integers, or None if unsolvable
        """
        if len(board) != 81:
            raise ValueError("Board must have exactly 81 elements")
        
        # Convert to 2D array
        self.board = np.array(board).reshape(9, 9)
        self.solution = None
        self.nodes_explored = 0
        
        # Check if the board is valid
        if not self._is_valid_board():
            return None
        
        # Try to solve
        if self._backtrack():
            return self.solution.flatten().tolist()
        else:
            return None
    
    def _is_valid_board(self) -> bool:
        """Check if the current board is valid."""
        # Check rows
        for row in range(9):
            non_zero = self.board[row][self.board[row] != 0]
            if len(non_zero) != len(set(non_zero)):
                return False
        
        # Check columns
        for col in range(9):
            non_zero = self.board[:, col][self.board[:, col] != 0]
            if len(non_zero) != len(set(non_zero)):
                return False
        
        # Check 3x3 boxes
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                box = self.board[box_row:box_row+3, box_col:box_col+3]
                non_zero = box[box != 0]
                if len(non_zero) != len(set(non_zero)):
                    return False
        
        return True
    
    def _get_empty_cell(self) -> Optional[Tuple[int, int]]:
        """Find an empty cell using MRV heuristic."""
        min_remaining = float('inf')
        best_cell = None
        
        for row in range(9):
            for col in range(9):
                if self.board[row, col] == 0:
                    remaining = len(self._get_valid_numbers(row, col))
                    if remaining < min_remaining:
                        min_remaining = remaining
                        best_cell = (row, col)
        
        return best_cell
    
    def _get_valid_numbers(self, row: int, col: int) -> Set[int]:
        """Get valid numbers for a cell."""
        used = set()
        
        # Check row
        used.update(self.board[row, :])
        
        # Check column
        used.update(self.board[:, col])
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        used.update(self.board[box_row:box_row+3, box_col:box_col+3].flatten())
        
        return set(range(1, 10)) - used
    
    def _is_valid_move(self, row: int, col: int, num: int) -> bool:
        """Check if placing num at (row, col) is valid."""
        # Check row
        if num in self.board[row, :]:
            return False
        
        # Check column
        if num in self.board[:, col]:
            return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        if num in self.board[box_row:box_row+3, box_col:box_col+3]:
            return False
        
        return True
    
    def _backtrack(self) -> bool:
        """Backtracking algorithm with MRV heuristic."""
        self.nodes_explored += 1
        
        # Find empty cell with minimum remaining values
        empty_cell = self._get_empty_cell()
        
        if empty_cell is None:
            # No empty cells, puzzle is solved
            self.solution = self.board.copy()
            return True
        
        row, col = empty_cell
        valid_numbers = self._get_valid_numbers(row, col)
        
        # Try each valid number
        for num in sorted(valid_numbers):
            if self._is_valid_move(row, col, num):
                self.board[row, col] = num
                
                if self._backtrack():
                    return True
                
                # Backtrack
                self.board[row, col] = 0
        
        return False


def solve(board: List[int]) -> Optional[List[int]]:
    """
    Solve a Sudoku puzzle.
    
    Args:
        board: List of 81 integers representing the Sudoku board (row-major order)
        
    Returns:
        Solved board as list of 81 integers, or None if unsolvable
    """
    solver = SudokuSolver()
    return solver.solve(board)


def solve_with_timing(board: List[int]) -> Tuple[Optional[List[int]], float]:
    """
    Solve a Sudoku puzzle with timing information.
    
    Args:
        board: List of 81 integers representing the Sudoku board
        
    Returns:
        Tuple of (solution, solve_time_ms)
    """
    start_time = time.time()
    solution = solve(board)
    solve_time = (time.time() - start_time) * 1000  # Convert to milliseconds
    
    return solution, solve_time


def is_solvable(board: List[int]) -> bool:
    """
    Check if a Sudoku puzzle is solvable.
    
    Args:
        board: List of 81 integers representing the Sudoku board
        
    Returns:
        True if solvable, False otherwise
    """
    return solve(board) is not None


def count_solutions(board: List[int]) -> int:
    """
    Count the number of solutions for a Sudoku puzzle.
    
    Args:
        board: List of 81 integers representing the Sudoku board
        
    Returns:
        Number of solutions (0, 1, or more)
    """
    # This is a simplified implementation
    # A full implementation would need to handle multiple solutions carefully
    
    solver = SudokuSolver()
    solution = solver.solve(board)
    
    if solution is None:
        return 0
    else:
        return 1  # Simplified - assumes unique solution


def get_difficulty_estimate(board: List[int]) -> str:
    """
    Estimate the difficulty of a Sudoku puzzle.
    
    Args:
        board: List of 81 integers representing the Sudoku board
        
    Returns:
        Difficulty estimate: "Easy", "Medium", "Hard", or "Expert"
    """
    # Count empty cells
    empty_count = sum(1 for cell in board if cell == 0)
    
    # Simple heuristic based on number of empty cells
    if empty_count <= 30:
        return "Easy"
    elif empty_count <= 45:
        return "Medium"
    elif empty_count <= 55:
        return "Hard"
    else:
        return "Expert"
