"""
8-Puzzle Solver Core Module

This module contains the A* algorithm implementation for solving 8-puzzle problems.
Complete implementation with Manhattan distance and linear conflict heuristics.
"""

from typing import List, Tuple, Dict, Set
import heapq


# Configuration flag for linear conflict heuristic
USE_LINEAR_CONFLICT = True

# Goal state for 8-puzzle
GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def is_solvable(state: List[int]) -> bool:
    """
    Check if the given 8-puzzle board is solvable using inversion count.
    For 3x3 puzzles: solvable iff number of inversions is even.
    
    Args:
        state: List of 9 integers representing the board (0 = empty space)
        
    Returns:
        True if the puzzle is solvable, False otherwise
    """
    # Count inversions (pairs where i < j but state[i] > state[j], ignoring 0)
    inversions = 0
    for i in range(9):
        if state[i] == 0:  # Skip empty space
            continue
        for j in range(i + 1, 9):
            if state[j] == 0:  # Skip empty space
                continue
            if state[i] > state[j]:
                inversions += 1
    
    # For 3x3 puzzle: solvable if inversions is even
    return inversions % 2 == 0


def neighbors(state: List[int]) -> List[List[int]]:
    """
    Generate all possible successor states from the current board.
    Blank space is represented by 0. Moves are up/down/left/right.
    
    Args:
        state: Current board state as list of 9 integers
        
    Returns:
        List of valid successor board states
    """
    successors = []
    
    # Find the position of the blank (0)
    blank_pos = state.index(0)
    row, col = blank_pos // 3, blank_pos % 3
    
    # Define possible moves: (row_delta, col_delta)
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
    
    for row_delta, col_delta in moves:
        new_row, new_col = row + row_delta, col + col_delta
        
        # Check if move is within bounds
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            new_blank_pos = new_row * 3 + new_col
            
            # Create new state by swapping blank with the tile
            new_state = state[:]
            new_state[blank_pos], new_state[new_blank_pos] = new_state[new_blank_pos], new_state[blank_pos]
            
            successors.append(new_state)
    
    return successors


def manhattan(state: List[int]) -> int:
    """
    Calculate Manhattan distance heuristic for the given board.
    Sum of distances each tile needs to move to reach its goal position.
    
    Args:
        state: Board state as list of 9 integers
        
    Returns:
        Manhattan distance to goal state (heuristic h(n))
    """
    distance = 0
    
    for i in range(9):
        if state[i] == 0:  # Skip empty space
            continue
        
        # Current position
        current_row, current_col = i // 3, i % 3
        
        # Goal position (tile value - 1, since tiles are 1-8)
        goal_pos = state[i] - 1
        goal_row, goal_col = goal_pos // 3, goal_pos % 3
        
        # Manhattan distance for this tile
        distance += abs(current_row - goal_row) + abs(current_col - goal_col)
    
    return distance


def linear_conflict(state: List[int]) -> int:
    """
    Calculate linear conflict heuristic.
    Counts pairs of tiles that are in the same row/column as their goal
    but in reverse order, requiring one to move out of the way.
    
    Args:
        state: Board state as list of 9 integers
        
    Returns:
        Number of linear conflicts (each conflict adds 2 to heuristic)
    """
    conflicts = 0
    
    # Check rows for conflicts
    for row in range(3):
        row_tiles = []
        for col in range(3):
            pos = row * 3 + col
            if state[pos] != 0:  # Skip empty space
                row_tiles.append((state[pos], pos))
        
        # Check for conflicts in this row
        for i in range(len(row_tiles)):
            for j in range(i + 1, len(row_tiles)):
                tile1, pos1 = row_tiles[i]
                tile2, pos2 = row_tiles[j]
                
                # Check if both tiles belong in this row
                goal_row1 = (tile1 - 1) // 3
                goal_row2 = (tile2 - 1) // 3
                
                if goal_row1 == row and goal_row2 == row:
                    # Check if they're in reverse order
                    if tile1 > tile2:
                        conflicts += 1
    
    # Check columns for conflicts
    for col in range(3):
        col_tiles = []
        for row in range(3):
            pos = row * 3 + col
            if state[pos] != 0:  # Skip empty space
                col_tiles.append((state[pos], pos))
        
        # Check for conflicts in this column
        for i in range(len(col_tiles)):
            for j in range(i + 1, len(col_tiles)):
                tile1, pos1 = col_tiles[i]
                tile2, pos2 = col_tiles[j]
                
                # Check if both tiles belong in this column
                goal_col1 = (tile1 - 1) % 3
                goal_col2 = (tile2 - 1) % 3
                
                if goal_col1 == col and goal_col2 == col:
                    # Check if they're in reverse order
                    if tile1 > tile2:
                        conflicts += 1
    
    return conflicts


def heuristic(state: List[int]) -> int:
    """
    Calculate combined heuristic value.
    
    Args:
        state: Board state as list of 9 integers
        
    Returns:
        Heuristic value (Manhattan + 2 * linear_conflict if enabled)
    """
    h = manhattan(state)
    if USE_LINEAR_CONFLICT:
        h += 2 * linear_conflict(state)
    return h


def a_star(start: List[int], goal: List[int] = [1, 2, 3, 4, 5, 6, 7, 8, 0]) -> Tuple[List[List[int]], Dict]:
    """
    Solve the 8-puzzle using A* algorithm.
    
    Args:
        start: Initial board state as list of 9 integers
        goal: Goal board state (default: [1,2,3,4,5,6,7,8,0])
        
    Returns:
        Tuple containing:
        - steps: List of board states from start to goal (includes start and goal)
        - meta: Dictionary with keys 'expanded', 'cost', 'max_frontier'
    """
    start_tuple = tuple(start)
    goal_tuple = tuple(goal)
    
    # Check if already at goal
    if start_tuple == goal_tuple:
        return [start], {'expanded': 0, 'cost': 0, 'max_frontier': 1}
    
    # Initialize data structures
    frontier = []  # Priority queue: (f, g, state_tuple, parent_tuple)
    heapq.heappush(frontier, (heuristic(start), 0, start_tuple, None))
    
    came_from = {}  # state_tuple -> parent_tuple
    g_score = {start_tuple: 0}  # state_tuple -> g_score
    f_score = {start_tuple: heuristic(start)}  # state_tuple -> f_score
    
    expanded = 0
    max_frontier = 1
    
    while frontier:
        # Update max frontier size
        max_frontier = max(max_frontier, len(frontier))
        
        # Get node with lowest f-score
        f, g, current_tuple, parent_tuple = heapq.heappop(frontier)
        expanded += 1
        
        # Check if we've reached the goal
        if current_tuple == goal_tuple:
            # Reconstruct path
            path = []
            node = current_tuple
            while node is not None:
                path.append(list(node))
                node = came_from.get(node)
            path.reverse()
            
            return path, {
                'expanded': expanded,
                'cost': g,
                'max_frontier': max_frontier
            }
        
        # Explore neighbors
        current_list = list(current_tuple)
        for neighbor_list in neighbors(current_list):
            neighbor_tuple = tuple(neighbor_list)
            
            # Calculate tentative g-score
            tentative_g = g_score[current_tuple] + 1
            
            # If we haven't seen this neighbor or found a better path
            if neighbor_tuple not in g_score or tentative_g < g_score[neighbor_tuple]:
                came_from[neighbor_tuple] = current_tuple
                g_score[neighbor_tuple] = tentative_g
                f_score[neighbor_tuple] = tentative_g + heuristic(neighbor_list)
                
                # Add to frontier with deterministic tie-breaking
                # Use (f, g, state_tuple) for tie-breaking: prefer lower g, then lexical order
                heapq.heappush(frontier, (f_score[neighbor_tuple], tentative_g, neighbor_tuple, current_tuple))
    
    # No solution found (shouldn't happen if puzzle is solvable)
    raise ValueError("No solution found - puzzle may be unsolvable")
