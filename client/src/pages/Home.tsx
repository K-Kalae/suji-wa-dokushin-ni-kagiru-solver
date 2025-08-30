import { useState } from 'react'
import { UploadDropzone } from '../components/UploadDropzone'
import { GridEditor } from '../components/GridEditor'
import { ImageWithOverlay } from '../components/ImageWithOverlay'
import { puzzleApi } from '../lib/api'
import { validateSudokuBoard, formatDuration } from '../lib/utils'
import type { Puzzle, ProcessingStatus } from '../types'
import { Loader2, CheckCircle, XCircle, Download } from 'lucide-react'

export function Home() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [puzzle, setPuzzle] = useState<Puzzle | null>(null)
  const [status, setStatus] = useState<ProcessingStatus>({ status: 'idle' })
  const [manualBoard, setManualBoard] = useState<number[]>(new Array(81).fill(0))
  const [showManualEditor, setShowManualEditor] = useState(false)

  const handleFileSelect = (file: File) => {
    setSelectedFile(file)
    setPuzzle(null)
    setStatus({ status: 'idle' })
  }

  const handleUpload = async () => {
    if (!selectedFile) return

    try {
      setStatus({ status: 'uploading', message: 'Uploading image...' })
      
      const uploadedPuzzle = await puzzleApi.upload(selectedFile)
      setPuzzle(uploadedPuzzle)
      setStatus({ status: 'success', message: 'Puzzle solved successfully!' })
    } catch (error) {
      console.error('Upload error:', error)
      setStatus({ 
        status: 'error', 
        message: error instanceof Error ? error.message : 'Failed to process image' 
      })
    }
  }

  const handleManualSolve = async () => {
    if (!validateSudokuBoard(manualBoard)) {
      setStatus({ 
        status: 'error', 
        message: 'Invalid Sudoku board. Please check your input.' 
      })
      return
    }

    try {
      setStatus({ status: 'processing', message: 'Solving puzzle...' })
      
      const result = await puzzleApi.solve(manualBoard)
      
      if (result.is_solvable) {
        setPuzzle({
          id: 'manual',
          created_at: new Date().toISOString(),
          source: 'manual',
          board_initial: manualBoard,
          board_solved: result.board_solved,
          status: 'success',
          timings: { solve: result.solve_time_ms }
        })
        setStatus({ status: 'success', message: 'Puzzle solved successfully!' })
      } else {
        setStatus({ 
          status: 'error', 
          message: 'This puzzle has no solution.' 
        })
      }
    } catch (error) {
      console.error('Solve error:', error)
      setStatus({ 
        status: 'error', 
        message: error instanceof Error ? error.message : 'Failed to solve puzzle' 
      })
    }
  }

  const handleDownloadOverlay = () => {
    if (puzzle?.overlay_url) {
      const link = document.createElement('a')
      link.href = puzzle.overlay_url
      link.download = `sudoku-solution-${puzzle.id}.png`
      link.click()
    }
  }

  const getStatusIcon = () => {
    switch (status.status) {
      case 'uploading':
      case 'processing':
        return <Loader2 className="h-5 w-5 animate-spin text-primary-600" />
      case 'success':
        return <CheckCircle className="h-5 w-5 text-success-600" />
      case 'error':
        return <XCircle className="h-5 w-5 text-red-600" />
      default:
        return null
    }
  }

  const getStatusColor = () => {
    switch (status.status) {
      case 'success':
        return 'text-success-600'
      case 'error':
        return 'text-red-600'
      default:
        return 'text-primary-600'
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-8">
      <div className="text-center space-y-4">
        <h1 className="text-4xl font-bold text-gray-900">
          Sudoku Solver
        </h1>
        <p className="text-lg text-gray-600 max-w-2xl mx-auto">
          Upload a photo of a Sudoku puzzle and get the solution instantly. 
          Our AI-powered system uses OCR to read the digits and solves the puzzle for you.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Upload Section */}
        <div className="space-y-6">
          <div className="card">
            <h2 className="text-xl font-semibold mb-4">Upload Image</h2>
            <UploadDropzone 
              onFileSelect={handleFileSelect}
              disabled={status.status === 'uploading' || status.status === 'processing'}
            />
            
            {selectedFile && (
              <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                <p className="text-sm text-gray-600">
                  Selected: <span className="font-medium">{selectedFile.name}</span>
                </p>
                <p className="text-xs text-gray-500">
                  Size: {(selectedFile.size / 1024).toFixed(1)} KB
                </p>
              </div>
            )}
            
            <button
              onClick={handleUpload}
              disabled={!selectedFile || status.status === 'uploading' || status.status === 'processing'}
              className="btn btn-primary w-full mt-4"
            >
              {status.status === 'uploading' ? 'Processing...' : 'Solve Puzzle'}
            </button>
          </div>

          {/* Manual Input Section */}
          <div className="card">
            <h2 className="text-xl font-semibold mb-4">Manual Input</h2>
            <button
              onClick={() => setShowManualEditor(!showManualEditor)}
              className="btn btn-secondary w-full"
            >
              {showManualEditor ? 'Hide Editor' : 'Show Manual Editor'}
            </button>
            
            {showManualEditor && (
              <div className="mt-4 space-y-4">
                <GridEditor
                  board={manualBoard}
                  onBoardChange={setManualBoard}
                  className="mx-auto"
                />
                <button
                  onClick={handleManualSolve}
                  disabled={status.status === 'processing'}
                  className="btn btn-success w-full"
                >
                  {status.status === 'processing' ? 'Solving...' : 'Solve Manually'}
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Results Section */}
        <div className="space-y-6">
          {/* Status */}
          {status.message && (
            <div className="card">
              <div className="flex items-center space-x-3">
                {getStatusIcon()}
                <span className={getStatusColor()}>{status.message}</span>
              </div>
            </div>
          )}

          {/* Puzzle Results */}
          {puzzle && (
            <div className="space-y-6">
              {/* Image with Overlay */}
              <div className="card">
                <h2 className="text-xl font-semibold mb-4">Solution</h2>
                <ImageWithOverlay
                  originalImageUrl={puzzle.warped_url}
                  overlayImageUrl={puzzle.overlay_url}
                  className="w-full"
                />
                {puzzle.overlay_url && (
                  <button
                    onClick={handleDownloadOverlay}
                    className="btn btn-secondary mt-4 w-full flex items-center justify-center space-x-2"
                  >
                    <Download className="h-4 w-4" />
                    <span>Download Solution</span>
                  </button>
                )}
              </div>

              {/* Grid Comparison */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="card">
                  <h3 className="text-lg font-semibold mb-3">Original</h3>
                  <GridEditor
                    board={puzzle.board_initial}
                    onBoardChange={() => {}}
                    readonly
                    className="mx-auto"
                  />
                </div>
                
                <div className="card">
                  <h3 className="text-lg font-semibold mb-3">Solution</h3>
                  <GridEditor
                    board={puzzle.board_solved || []}
                    onBoardChange={() => {}}
                    readonly
                    className="mx-auto"
                  />
                </div>
              </div>

              {/* Statistics */}
              {puzzle.timings && (
                <div className="card">
                  <h3 className="text-lg font-semibold mb-3">Processing Statistics</h3>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="text-gray-600">Total Time:</span>
                      <span className="ml-2 font-medium">
                        {formatDuration(puzzle.timings.total || 0)}
                      </span>
                    </div>
                    <div>
                      <span className="text-gray-600">Solve Time:</span>
                      <span className="ml-2 font-medium">
                        {formatDuration(puzzle.timings.solve || 0)}
                      </span>
                    </div>
                    {puzzle.ocr_conf_stats && (
                      <>
                        <div>
                          <span className="text-gray-600">OCR Confidence:</span>
                          <span className="ml-2 font-medium">
                            {puzzle.ocr_conf_stats.average.toFixed(1)}%
                          </span>
                        </div>
                        <div>
                          <span className="text-gray-600">Low Confidence Cells:</span>
                          <span className="ml-2 font-medium">
                            {puzzle.ocr_conf_stats.low_confidence_cells}
                          </span>
                        </div>
                      </>
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
