const API_BASE_URL = 'http://localhost:5001/api'

export interface SolveResponse {
  steps: number[][]
  expanded: number
  cost: number
  max_frontier: number
}

export interface SolveRequest {
  start: number[]
  heuristic?: 'manhattan' | 'manhattan_linear_conflict'
}

export interface RandomBoardResponse {
  board: number[]
}

export const solvePuzzle = async (board: number[], heuristic: 'manhattan' | 'manhattan_linear_conflict' = 'manhattan'): Promise<SolveResponse> => {
  const response = await fetch(`${API_BASE_URL}/solve`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ start: board, heuristic }),
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.error || 'Failed to solve puzzle')
  }

  return response.json()
}

export const getRandomBoard = async (): Promise<number[]> => {
  const response = await fetch(`${API_BASE_URL}/random`)
  
  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.error || 'Failed to get random board')
  }

  const data: RandomBoardResponse = await response.json()
  return data.board
}

export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await fetch(`${API_BASE_URL}/health`)
  
  if (!response.ok) {
    throw new Error('Health check failed')
  }

  return response.json()
}
