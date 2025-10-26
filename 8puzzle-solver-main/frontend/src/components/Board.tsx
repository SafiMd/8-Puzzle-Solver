import React from 'react'

interface BoardProps {
  board: number[]
  isGoal?: boolean
  className?: string
}

const Board: React.FC<BoardProps> = ({ board, isGoal = false, className = '' }) => {
  const goalBoard = [1, 2, 3, 4, 5, 6, 7, 8, 0]

  return (
    <div className={`bg-white rounded-xl shadow-lg p-6 ${className}`}>
      <h2 className="text-xl font-semibold mb-4 text-center text-gray-800">
        {isGoal ? '🎉 Goal Reached!' : 'Current Board'}
      </h2>
      
      <div className="grid grid-cols-3 gap-2 max-w-xs mx-auto">
        {board.map((value, index) => {
          const isCorrectPosition = value === goalBoard[index]
          const isEmpty = value === 0
          
          return (
            <div
              key={index}
              className={`
                w-16 h-16 flex items-center justify-center text-2xl font-bold rounded-lg border-2 
                transition-all duration-300 ease-in-out transform hover:scale-105
                ${isEmpty 
                  ? 'bg-gray-100 border-gray-300 relative overflow-hidden' 
                  : isCorrectPosition 
                    ? 'bg-green-500 text-white border-green-600 shadow-lg' 
                    : 'bg-blue-500 text-white border-blue-600 hover:bg-blue-600 shadow-md'
                }
              `}
            >
              {isEmpty ? (
                <div className="absolute inset-0 opacity-20">
                  <div className="w-full h-full bg-gradient-to-br from-gray-300 to-gray-400 rounded-lg">
                    <div className="absolute inset-0 flex items-center justify-center">
                      <div className="w-2 h-2 bg-gray-500 rounded-full"></div>
                    </div>
                  </div>
                </div>
              ) : (
                <span className="transition-all duration-200">{value}</span>
              )}
            </div>
          )
        })}
      </div>
      
      <div className="mt-4 text-center text-sm text-gray-600">
        {isGoal ? 'Perfect! All tiles are in their correct positions.' : 'Move tiles to reach the goal state.'}
      </div>
    </div>
  )
}

export default Board
