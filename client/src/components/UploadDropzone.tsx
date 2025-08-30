import { useState, useCallback } from 'react'
import { Upload, Image as ImageIcon } from 'lucide-react'
import { cn } from '../lib/utils'

interface UploadDropzoneProps {
  onFileSelect: (file: File) => void
  disabled?: boolean
  className?: string
}

export function UploadDropzone({ onFileSelect, disabled = false, className }: UploadDropzoneProps) {
  const [isDragOver, setIsDragOver] = useState(false)
  const [dragCounter, setDragCounter] = useState(0)

  const handleDragEnter = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragCounter(prev => prev + 1)
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragCounter(prev => prev - 1)
    if (dragCounter === 1) {
      setIsDragOver(false)
    }
  }, [dragCounter])

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragOver(false)
    setDragCounter(0)

    if (disabled) return

    const files = Array.from(e.dataTransfer.files)
    const imageFile = files.find(file => file.type.startsWith('image/'))
    
    if (imageFile) {
      onFileSelect(imageFile)
    }
  }, [onFileSelect, disabled])

  const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || [])
    const imageFile = files.find(file => file.type.startsWith('image/'))
    
    if (imageFile) {
      onFileSelect(imageFile)
    }
  }, [onFileSelect])

  return (
    <div
      className={cn(
        'relative border-2 border-dashed rounded-lg p-8 text-center transition-colors',
        isDragOver && !disabled
          ? 'border-primary-500 bg-primary-50'
          : 'border-gray-300 hover:border-gray-400',
        disabled && 'opacity-50 cursor-not-allowed',
        className
      )}
      onDragEnter={handleDragEnter}
      onDragLeave={handleDragLeave}
      onDragOver={handleDragOver}
      onDrop={handleDrop}
    >
      <input
        type="file"
        accept="image/*"
        onChange={handleFileInput}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        disabled={disabled}
      />
      
      <div className="flex flex-col items-center space-y-4">
        {isDragOver ? (
          <Upload className="h-12 w-12 text-primary-500" />
        ) : (
          <ImageIcon className="h-12 w-12 text-gray-400" />
        )}
        
        <div className="space-y-2">
          <h3 className="text-lg font-medium text-gray-900">
            {isDragOver ? 'Drop your Sudoku image here' : 'Upload a Sudoku image'}
          </h3>
          <p className="text-sm text-gray-500">
            Drag and drop an image file, or click to browse
          </p>
        </div>
        
        {!disabled && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => document.querySelector('input[type="file"]')?.click()}
          >
            Choose File
          </button>
        )}
      </div>
    </div>
  )
}
