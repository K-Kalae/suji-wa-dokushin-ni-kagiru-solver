export interface Puzzle {
  id: string
  created_at: string
  source: 'upload' | 'manual'
  original_path?: string
  warped_path?: string
  overlay_path?: string
  board_initial: number[]
  board_solved?: number[]
  status: 'success' | 'fail' | 'processing'
  overlay_url?: string
  warped_url?: string
  timings?: Record<string, number>
  ocr_conf_stats?: {
    average: number
    min: number
    max: number
    low_confidence_cells: number
  }
}

export interface PuzzleListResponse {
  puzzles: Puzzle[]
  total: number
  page: number
  per_page: number
}

export interface PuzzleSolveRequest {
  board: number[]
}

export interface PuzzleSolveResponse {
  board_solved: number[]
  is_solvable: boolean
  solve_time_ms: number
}

export interface UploadResponse {
  puzzle: Puzzle
}

export interface ProcessingStatus {
  status: 'idle' | 'uploading' | 'processing' | 'success' | 'error'
  message?: string
  progress?: number
}
