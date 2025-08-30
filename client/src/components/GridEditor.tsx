import { useState, useEffect } from 'react'
import { cn } from '../lib/utils'

interface GridEditorProps {
  board: number[]
  onBoardChange: (board: number[]) => void
  readonly?: boolean
  className?: string
}

export function GridEditor({ board, onBoardChange, readonly = false, className }: GridEditorProps) {
  const [localBoard, setLocalBoard] = useState<number[]>(board)

  useEffect(() => {
    setLocalBoard(board)
  }, [board])

  const handleCellChange = (index: number, value: string) => {
    if (readonly) return
    
    const numValue = value === '' ? 0 : parseInt(value, 10)
    if (isNaN(numValue) || numValue < 0 || numValue > 9) return
    
    const newBoard = [...localBoard]
    newBoard[index] = numValue
    setLocalBoard(newBoard)
    onBoardChange(newBoard)
  }

  const handleKeyDown = (e: React.KeyboardEvent, index: number) => {
    if (readonly) return
    
    const { key } = e
    
    if (key === 'Backspace' || key === 'Delete') {
      handleCellChange(index, '')
    } else if (key >= '0' && key <= '9') {
      handleCellChange(index, key)
    } else if (key === 'ArrowUp' && index >= 9) {
      e.preventDefault()
      const input = document.querySelector(`input[data-index="${index - 9}"]`) as HTMLInputElement
      input?.focus()
    } else if (key === 'ArrowDown' && index < 72) {
      e.preventDefault()
      const input = document.querySelector(`input[data-index="${index + 9}"]`) as HTMLInputElement
      input?.focus()
    } else if (key === 'ArrowLeft' && index % 9 !== 0) {
      e.preventDefault()
      const input = document.querySelector(`input[data-index="${index - 1}"]`) as HTMLInputElement
      input?.focus()
    } else if (key === 'ArrowRight' && index % 9 !== 8) {
      e.preventDefault()
      const input = document.querySelector(`input[data-index="${index + 1}"]`) as HTMLInputElement
      input?.focus()
    }
  }

  const getCellClass = (index: number) => {
    const row = Math.floor(index / 9)
    const col = index % 9
    const boxRow = Math.floor(row / 3)
    const boxCol = Math.floor(col / 3)
    
    return cn(
      'w-10 h-10 text-center text-lg font-medium border border-gray-300 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent',
      // Box borders
      boxRow === 0 && 'border-t-2',
      boxRow === 2 && 'border-b-2',
      boxCol === 0 && 'border-l-2',
      boxCol === 2 && 'border-r-2',
      // Cell borders
      row === 0 && 'border-t-2',
      row === 8 && 'border-b-2',
      col === 0 && 'border-l-2',
      col === 8 && 'border-r-2',
      // Background colors
      readonly ? 'bg-gray-100' : 'bg-white',
      localBoard[index] === 0 ? 'text-gray-400' : 'text-gray-900'
    )
  }

  return (
    <div className={cn('grid grid-cols-9 gap-0 border-2 border-gray-400 w-fit', className)}>
      {localBoard.map((value, index) => (
        <input
          key={index}
          type="text"
          value={value === 0 ? '' : value.toString()}
          onChange={(e) => handleCellChange(index, e.target.value)}
          onKeyDown={(e) => handleKeyDown(e, index)}
          className={getCellClass(index)}
          data-index={index}
          readOnly={readonly}
          maxLength={1}
        />
      ))}
    </div>
  )
}
