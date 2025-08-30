import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { puzzleApi } from '../lib/api'
import { formatDate } from '../lib/utils'
import type { Puzzle } from '../types'
import { Grid3X3, Calendar, Clock, Eye } from 'lucide-react'

export function History() {
  const [puzzles, setPuzzles] = useState<Puzzle[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [hasMore, setHasMore] = useState(true)

  const loadPuzzles = async (pageNum: number = 1) => {
    try {
      setLoading(true)
      setError(null)
      
      const response = await puzzleApi.list(pageNum, 10)
      setPuzzles(response.puzzles)
      setTotal(response.total)
      setHasMore(response.page * response.per_page < response.total)
    } catch (err) {
      setError('Failed to load puzzles')
      console.error('Error loading puzzles:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadPuzzles(page)
  }, [page])

  const handleLoadMore = () => {
    if (hasMore) {
      setPage(prev => prev + 1)
    }
  }

  const getStatusBadge = (status: string) => {
    const baseClasses = 'px-2 py-1 rounded-full text-xs font-medium'
    
    switch (status) {
      case 'success':
        return `${baseClasses} bg-success-100 text-success-800`
      case 'fail':
        return `${baseClasses} bg-red-100 text-red-800`
      case 'processing':
        return `${baseClasses} bg-yellow-100 text-yellow-800`
      default:
        return `${baseClasses} bg-gray-100 text-gray-800`
    }
  }

  const getSourceIcon = (source: string) => {
    switch (source) {
      case 'upload':
        return <Grid3X3 className="h-4 w-4" />
      case 'manual':
        return <Grid3X3 className="h-4 w-4" />
      default:
        return <Grid3X3 className="h-4 w-4" />
    }
  }

  if (loading && puzzles.length === 0) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading puzzles...</p>
        </div>
      </div>
    )
  }

  if (error && puzzles.length === 0) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="text-center py-12">
          <p className="text-red-600">{error}</p>
          <button
            onClick={() => loadPuzzles(1)}
            className="btn btn-primary mt-4"
          >
            Try Again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Puzzle History</h1>
        <div className="text-sm text-gray-600">
          {total} puzzles total
        </div>
      </div>

      {puzzles.length === 0 ? (
        <div className="text-center py-12">
          <Grid3X3 className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">No puzzles yet</h3>
          <p className="text-gray-600 mb-4">
            Start by solving your first Sudoku puzzle!
          </p>
          <Link to="/" className="btn btn-primary">
            Solve a Puzzle
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {puzzles.map((puzzle) => (
            <div key={puzzle.id} className="card hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex items-start space-x-4">
                  <div className="flex-shrink-0">
                    <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
                      {getSourceIcon(puzzle.source)}
                    </div>
                  </div>
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center space-x-2 mb-2">
                      <h3 className="text-lg font-medium text-gray-900">
                        Puzzle {puzzle.id.slice(0, 8)}
                      </h3>
                      <span className={getStatusBadge(puzzle.status)}>
                        {puzzle.status}
                      </span>
                    </div>
                    
                    <div className="flex items-center space-x-4 text-sm text-gray-600">
                      <div className="flex items-center space-x-1">
                        <Calendar className="h-4 w-4" />
                        <span>{formatDate(puzzle.created_at)}</span>
                      </div>
                      
                      {puzzle.timings?.total && (
                        <div className="flex items-center space-x-1">
                          <Clock className="h-4 w-4" />
                          <span>{(puzzle.timings.total / 1000).toFixed(2)}s</span>
                        </div>
                      )}
                      
                      <div className="flex items-center space-x-1">
                        <span>Source:</span>
                        <span className="capitalize">{puzzle.source}</span>
                      </div>
                    </div>
                    
                    {puzzle.ocr_conf_stats && (
                      <div className="mt-2 text-sm text-gray-600">
                        <span>OCR Confidence: </span>
                        <span className="font-medium">
                          {puzzle.ocr_conf_stats.average.toFixed(1)}%
                        </span>
                        {puzzle.ocr_conf_stats.low_confidence_cells > 0 && (
                          <span className="ml-2 text-yellow-600">
                            ({puzzle.ocr_conf_stats.low_confidence_cells} low confidence cells)
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                </div>
                
                <div className="flex items-center space-x-2">
                  {puzzle.overlay_url && (
                    <a
                      href={puzzle.overlay_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn btn-secondary text-sm"
                    >
                      <Eye className="h-4 w-4 mr-1" />
                      View Solution
                    </a>
                  )}
                  
                  <Link
                    to={`/?puzzle=${puzzle.id}`}
                    className="btn btn-primary text-sm"
                  >
                    View Details
                  </Link>
                </div>
              </div>
            </div>
          ))}
          
          {hasMore && (
            <div className="text-center pt-4">
              <button
                onClick={handleLoadMore}
                disabled={loading}
                className="btn btn-secondary"
              >
                {loading ? 'Loading...' : 'Load More'}
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
