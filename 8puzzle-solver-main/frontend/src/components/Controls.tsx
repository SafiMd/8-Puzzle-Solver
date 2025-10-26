import React from 'react'

interface ControlsProps {
  onSolve: () => void
  onRandom: () => void
  onPlayPause: () => void
  onStepForward: () => void
  onStepBack: () => void
  onHeuristicChange: (heuristic: 'manhattan' | 'manhattan_linear_conflict') => void
  onSpeedChange: (speed: number) => void
  isSolving: boolean
  isPlaying: boolean
  steps: number[][]
  currentStep: number
  expanded: number
  cost: number
  maxFrontier: number
  heuristic: 'manhattan' | 'manhattan_linear_conflict'
  animationSpeed: number
}

const Controls: React.FC<ControlsProps> = ({
  onSolve,
  onRandom,
  onPlayPause,
  onStepForward,
  onStepBack,
  onHeuristicChange,
  onSpeedChange,
  isSolving,
  isPlaying,
  steps,
  currentStep,
  expanded,
  cost,
  maxFrontier,
  heuristic,
  animationSpeed
}) => {
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowLeft') {
      onStepBack()
    } else if (e.key === 'ArrowRight') {
      onStepForward()
    } else if (e.key === ' ') {
      e.preventDefault()
      onPlayPause()
    }
  }

  return (
    <div className="bg-white rounded-xl shadow-lg p-6" onKeyDown={handleKeyDown} tabIndex={0}>
      <h2 className="text-xl font-semibold mb-4 text-gray-800">Controls</h2>
      
      <div className="space-y-4">
        {/* Main Action Buttons */}
        <div className="flex gap-3">
          <button
            onClick={onRandom}
            disabled={isSolving}
            aria-label="Generate random solvable board"
            className={`flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              isSolving
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-green-500 text-white hover:bg-green-600 hover:shadow-md transform hover:scale-105'
            }`}
          >
            🎲 Randomize
          </button>
          
          <button
            onClick={onSolve}
            disabled={isSolving}
            aria-label="Solve the current puzzle"
            className={`flex-1 px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
              isSolving
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-blue-500 text-white hover:bg-blue-600 hover:shadow-md transform hover:scale-105'
            }`}
          >
            {isSolving ? '⏳ Solving...' : '🧠 Solve'}
          </button>
        </div>

        {/* Heuristic Selection */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-700">
            Heuristic Function
          </label>
          <select
            value={heuristic}
            onChange={(e) => onHeuristicChange(e.target.value as 'manhattan' | 'manhattan_linear_conflict')}
            disabled={isSolving}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
          >
            <option value="manhattan">Manhattan Distance</option>
            <option value="manhattan_linear_conflict">Manhattan + Linear Conflict</option>
          </select>
        </div>

        {/* Animation Controls */}
        {steps.length > 0 && (
          <div className="space-y-3 border-t pt-4">
            <div className="text-sm text-gray-600">
              Solution found! Use controls below to step through the solution.
            </div>
            
            <div className="flex gap-2">
              <button
                onClick={onStepBack}
                disabled={currentStep === 0}
                aria-label="Step backward"
                className="px-3 py-2 text-sm bg-gray-200 rounded-lg hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
              >
                ⏮️
              </button>
              
              <button
                onClick={onPlayPause}
                aria-label={isPlaying ? 'Pause animation' : 'Play animation'}
                className="px-3 py-2 text-sm bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-all duration-200"
              >
                {isPlaying ? '⏸️' : '▶️'}
              </button>
              
              <button
                onClick={onStepForward}
                disabled={currentStep === steps.length - 1}
                aria-label="Step forward"
                className="px-3 py-2 text-sm bg-gray-200 rounded-lg hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
              >
                ⏭️
              </button>
            </div>
            
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Step {currentStep + 1} of {steps.length}</span>
                <span>{cost} moves</span>
              </div>
              
              <input
                type="range"
                min="0"
                max={steps.length - 1}
                value={currentStep}
                onChange={(e) => {
                  const step = parseInt(e.target.value)
                  if (step < currentStep) {
                    for (let i = 0; i < currentStep - step; i++) {
                      onStepBack()
                    }
                  } else if (step > currentStep) {
                    for (let i = 0; i < step - currentStep; i++) {
                      onStepForward()
                    }
                  }
                }}
                className="w-full"
              />
            </div>
          </div>
        )}

        {/* Animation Speed Control */}
        <div className="space-y-2 border-t pt-4">
          <label className="block text-sm font-medium text-gray-700">
            Animation Speed
          </label>
          <div className="flex items-center gap-3">
            <span className="text-sm text-gray-600">Slow</span>
            <input
              type="range"
              min="50"
              max="800"
              value={animationSpeed}
              onChange={(e) => onSpeedChange(parseInt(e.target.value))}
              className="flex-1"
            />
            <span className="text-sm text-gray-600">Fast</span>
            <span className="text-sm font-mono text-gray-500 w-12">
              {animationSpeed}ms
            </span>
          </div>
        </div>

        {/* Algorithm Stats */}
        {expanded > 0 && (
          <div className="text-sm text-gray-600 bg-gray-50 p-3 rounded-lg border">
            <div className="font-semibold mb-2">Algorithm Statistics</div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div>Nodes Expanded: <span className="font-mono">{expanded}</span></div>
              <div>Solution Cost: <span className="font-mono">{cost}</span></div>
              <div>Max Frontier: <span className="font-mono">{maxFrontier}</span></div>
              <div>Heuristic: <span className="font-mono">{heuristic === 'manhattan' ? 'Manhattan' : 'Manhattan+LC'}</span></div>
            </div>
          </div>
        )}

        {/* Keyboard Shortcuts Help */}
        <div className="text-xs text-gray-500 bg-gray-50 p-2 rounded border">
          <div className="font-semibold mb-1">Keyboard Shortcuts:</div>
          <div>← → Step through solution</div>
          <div>Space Play/Pause animation</div>
        </div>
      </div>
    </div>
  )
}

export default Controls
