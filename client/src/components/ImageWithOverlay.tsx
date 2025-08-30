import { useState, useRef, useEffect } from 'react'
import { cn } from '../lib/utils'

interface ImageWithOverlayProps {
  originalImageUrl?: string
  overlayImageUrl?: string
  className?: string
}

export function ImageWithOverlay({ originalImageUrl, overlayImageUrl, className }: ImageWithOverlayProps) {
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    if (!originalImageUrl || !overlayImageUrl) {
      setIsLoading(false)
      return
    }

    const loadImages = async () => {
      try {
        setIsLoading(true)
        setError(null)

        const [originalImg, overlayImg] = await Promise.all([
          loadImage(originalImageUrl),
          loadImage(overlayImageUrl)
        ])

        const canvas = canvasRef.current
        if (!canvas) return

        const ctx = canvas.getContext('2d')
        if (!ctx) return

        // Set canvas size to match original image
        canvas.width = originalImg.width
        canvas.height = originalImg.height

        // Draw original image
        ctx.drawImage(originalImg, 0, 0)

        // Draw overlay image
        ctx.drawImage(overlayImg, 0, 0)

        setIsLoading(false)
      } catch (err) {
        setError('Failed to load images')
        setIsLoading(false)
        console.error('Error loading images:', err)
      }
    }

    loadImages()
  }, [originalImageUrl, overlayImageUrl])

  const loadImage = (src: string): Promise<HTMLImageElement> => {
    return new Promise((resolve, reject) => {
      const img = new Image()
      img.crossOrigin = 'anonymous'
      img.onload = () => resolve(img)
      img.onerror = () => reject(new Error(`Failed to load image: ${src}`))
      img.src = src
    })
  }

  if (!originalImageUrl && !overlayImageUrl) {
    return (
      <div className={cn('flex items-center justify-center h-64 bg-gray-100 rounded-lg', className)}>
        <p className="text-gray-500">No image available</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className={cn('flex items-center justify-center h-64 bg-gray-100 rounded-lg', className)}>
        <p className="text-red-500">{error}</p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className={cn('flex items-center justify-center h-64 bg-gray-100 rounded-lg', className)}>
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className={cn('relative', className)}>
      {originalImageUrl && !overlayImageUrl && (
        <img
          src={originalImageUrl}
          alt="Original Sudoku"
          className="w-full h-auto rounded-lg shadow-sm"
        />
      )}
      
      {overlayImageUrl && (
        <canvas
          ref={canvasRef}
          className="w-full h-auto rounded-lg shadow-sm"
        />
      )}
    </div>
  )
}
