import React, { useState, useEffect, useCallback } from 'react'
import Board from './components/Board'
import Controls from './components/Controls'
import { solvePuzzle, getRandomBoard } from './lib/api'

interface PuzzleState {
  board: number[]
  steps: number[][]
  currentStep: number
  isSolving: boolean
  isPlaying: boolean
  expanded: number
  cost: number
  maxFrontier: number
  heuristic: 'manhattan' | 'manhattan_linear_conflict'
  animationSpeed: number
  error: string | null
}

const App: React.FC = () => {
  const [puzzle, setPuzzle] = useState<PuzzleState>({
    board: [1, 2, 3, 4, 5, 6, 7, 0, 8],
    steps: [],
    currentStep: 0,
    isSolving: false,
    isPlaying: false,
    expanded: 0,
    cost: 0,
    maxFrontier: 0,
    heuristic: 'manhattan',
    animationSpeed: 300,
    error: null
  })

  const [animationInterval, setAnimationInterval] = useState<NodeJS.Timeout | null>(null)

  // Auto-play animation
  useEffect(() => {
    if (puzzle.isPlaying && puzzle.steps.length > 0) {
      const interval = setInterval(() => {
        setPuzzle(prev => {
          if (prev.currentStep < prev.steps.length - 1) {
            return {
              ...prev,
              currentStep: prev.currentStep + 1,
              board: prev.steps[prev.currentStep + 1]
            }
          } else {
            return { ...prev, isPlaying: false }
          }
        })
      }, puzzle.animationSpeed)
      setAnimationInterval(interval)
    } else {
      if (animationInterval) {
        clearInterval(animationInterval)
        setAnimationInterval(null)
      }
    }

    return () => {
      if (animationInterval) {
        clearInterval(animationInterval)
      }
    }
  }, [puzzle.isPlaying, puzzle.steps.length, puzzle.currentStep, puzzle.animationSpeed])

  const showToast = useCallback((message: string) => {
    // Simple toast implementation
    const toast = document.createElement('div')
    toast.className = 'fixed top-4 right-4 bg-red-500 text-white px-4 py-2 rounded-lg shadow-lg z-50 transition-all duration-300'
    toast.textContent = message
    document.body.appendChild(toast)
    
    setTimeout(() => {
      toast.remove()
    }, 3000)
  }, [])

  const handleSolve = async () => {
    setPuzzle(prev => ({ ...prev, isSolving: true, error: null }))
    
    try {
      const result = await solvePuzzle(puzzle.board, puzzle.heuristic)
      setPuzzle(prev => ({
        ...prev,
        steps: result.steps,
        expanded: result.expanded,
        cost: result.cost,
        maxFrontier: result.max_frontier,
        currentStep: 0,
        isSolving: false,
        board: result.steps[0] || prev.board
      }))
    } catch (error: any) {
      console.error('Failed to solve puzzle:', error)
      
      if (error.message.includes('501') || error.message.includes('solver_unimplemented')) {
        showToast('Implement A* in backend/solver_core.py.')
      } else {
        showToast(error.message || 'Failed to solve puzzle')
      }
      
      setPuzzle(prev => ({ ...prev, isSolving: false, error: error.message }))
    }
  }

  const handleRandom = async () => {
    setPuzzle(prev => ({ ...prev, isSolving: true, error: null }))
    
    try {
      const randomBoard = await getRandomBoard()
      setPuzzle(prev => ({
        ...prev,
        board: randomBoard,
        steps: [],
        currentStep: 0,
        expanded: 0,
        cost: 0,
        maxFrontier: 0,
        isSolving: false,
        isPlaying: false
      }))
    } catch (error: any) {
      console.error('Failed to get random board:', error)
      showToast(error.message || 'Failed to generate random board')
      setPuzzle(prev => ({ ...prev, isSolving: false, error: error.message }))
    }
  }

  const handlePlayPause = () => {
    setPuzzle(prev => ({ ...prev, isPlaying: !prev.isPlaying }))
  }

  const handleStepForward = () => {
    setPuzzle(prev => {
      if (prev.currentStep < prev.steps.length - 1) {
        const newStep = prev.currentStep + 1
        return {
          ...prev,
          currentStep: newStep,
          board: prev.steps[newStep],
          isPlaying: false
        }
      }
      return prev
    })
  }

  const handleStepBack = () => {
    setPuzzle(prev => {
      if (prev.currentStep > 0) {
        const newStep = prev.currentStep - 1
        return {
          ...prev,
          currentStep: newStep,
          board: prev.steps[newStep],
          isPlaying: false
        }
      }
      return prev
    })
  }

  const handleHeuristicChange = (heuristic: 'manhattan' | 'manhattan_linear_conflict') => {
    setPuzzle(prev => ({ ...prev, heuristic }))
  }

  const handleSpeedChange = (speed: number) => {
    setPuzzle(prev => ({ ...prev, animationSpeed: speed }))
  }

  const isGoal = puzzle.board.every((val, idx) => val === (idx + 1) % 9)

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-8">
      <div className="max-w-7xl mx-auto px-4">
        <header className="text-center mb-8">
          <h1 className="text-5xl font-bold text-gray-900 mb-2 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            8-Puzzle Solver
          </h1>
          <p className="text-gray-600 text-lg">
            Solve the classic sliding puzzle using A* algorithm with advanced heuristics
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column - Board and Controls */}
          <div className="space-y-6">
            <Board 
              board={puzzle.board}
              isGoal={isGoal}
              className="transition-all duration-500"
            />
            
            <Controls
              onSolve={handleSolve}
              onRandom={handleRandom}
              onPlayPause={handlePlayPause}
              onStepForward={handleStepForward}
              onStepBack={handleStepBack}
              onHeuristicChange={handleHeuristicChange}
              onSpeedChange={handleSpeedChange}
              isSolving={puzzle.isSolving}
              isPlaying={puzzle.isPlaying}
              steps={puzzle.steps}
              currentStep={puzzle.currentStep}
              expanded={puzzle.expanded}
              cost={puzzle.cost}
              maxFrontier={puzzle.maxFrontier}
              heuristic={puzzle.heuristic}
              animationSpeed={puzzle.animationSpeed}
            />
          </div>

          {/* Right Column - Solution Timeline and Stats */}
          <div className="space-y-6">
            {/* Solution Timeline */}
            {puzzle.steps.length > 0 && (
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h2 className="text-xl font-semibold mb-4 text-gray-800">Solution Timeline</h2>
                
                <div className="space-y-4">
                  <div className="flex items-center justify-between text-sm text-gray-600">
                    <span>Step {puzzle.currentStep + 1} of {puzzle.steps.length}</span>
                    <span className="font-mono">{puzzle.cost} moves total</span>
                  </div>
                  
                  <div className="bg-gray-50 rounded-lg p-4">
                    <div className="text-sm font-medium text-gray-700 mb-2">Current Step:</div>
                    <Board 
                      board={puzzle.board}
                      isGoal={isGoal}
                      className="bg-white"
                    />
                  </div>
                  
                  {puzzle.steps.length > 1 && (
                    <div className="space-y-2">
                      <div className="text-sm font-medium text-gray-700">Solution Path:</div>
                      <div className="grid grid-cols-3 gap-2 max-h-40 overflow-y-auto">
                        {puzzle.steps.map((step, index) => (
                          <div
                            key={index}
                            className={`p-2 rounded border-2 transition-all duration-200 cursor-pointer ${
                              index === puzzle.currentStep
                                ? 'border-blue-500 bg-blue-50'
                                : 'border-gray-200 hover:border-gray-300'
                            }`}
                            onClick={() => {
                              setPuzzle(prev => ({
                                ...prev,
                                currentStep: index,
                                board: step,
                                isPlaying: false
                              }))
                            }}
                          >
                            <div className="grid grid-cols-3 gap-1">
                              {step.map((value, idx) => (
                                <div
                                  key={idx}
                                  className={`w-4 h-4 text-xs flex items-center justify-center rounded ${
                                    value === 0
                                      ? 'bg-gray-200'
                                      : 'bg-blue-500 text-white'
                                  }`}
                                >
                                  {value === 0 ? '' : value}
                                </div>
                              ))}
                            </div>
                            <div className="text-xs text-center mt-1 text-gray-500">
                              Step {index + 1}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Algorithm Statistics */}
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h2 className="text-xl font-semibold mb-4 text-gray-800">Algorithm Statistics</h2>
              
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-blue-50 rounded-lg p-4">
                  <div className="text-2xl font-bold text-blue-600">{puzzle.expanded}</div>
                  <div className="text-sm text-gray-600">Nodes Expanded</div>
                </div>
                
                <div className="bg-green-50 rounded-lg p-4">
                  <div className="text-2xl font-bold text-green-600">{puzzle.cost}</div>
                  <div className="text-sm text-gray-600">Solution Cost</div>
                </div>
                
                <div className="bg-purple-50 rounded-lg p-4">
                  <div className="text-2xl font-bold text-purple-600">{puzzle.maxFrontier}</div>
                  <div className="text-sm text-gray-600">Max Frontier</div>
                </div>
                
                <div className="bg-orange-50 rounded-lg p-4">
                  <div className="text-lg font-bold text-orange-600">
                    {puzzle.heuristic === 'manhattan' ? 'Manhattan' : 'Manhattan+LC'}
                  </div>
                  <div className="text-sm text-gray-600">Heuristic</div>
                </div>
              </div>
            </div>

            {/* Error Display */}
            {puzzle.error && (
              <div className="bg-red-50 border border-red-200 rounded-xl p-4">
                <div className="text-red-800 font-medium">Error:</div>
                <div className="text-red-600 text-sm">{puzzle.error}</div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
