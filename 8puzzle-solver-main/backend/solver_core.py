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
"""
8-Puzzle • A* Solver (Manhattan + optional Linear Conflict)

This module implements an A* search to solve the classic 8-puzzle.
It keeps things readable and well-documented while preserving your
original behavior, including the optional linear-conflict boost.

Tiles are 1..8 and 0 is the blank. Goal is (1,2,3,4,5,6,7,8,0).
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Tuple
import heapq


# Toggle whether linear conflict is added to the Manhattan heuristic.
USE_LINEAR_CONFLICT: bool = True

# Canonical goal state for the 8-puzzle (row-major).
GOAL_STATE: Tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 0)

# Type alias for states (immutable so they work as dict keys).
State = Tuple[int, ...]

def is_solvable(state: List[int]) -> bool:
    """
    Check if a 3x3 (8-puzzle) state is solvable using inversion count.

    For 3x3 boards: solvable ⇔ number of inversions is even.
    (Ignore the blank when counting inversions.)

    Args:
        state: Flat list of length 9 (0..8), where 0 is the blank.

    Returns:
        True if solvable, False otherwise.
    """
    inversions = 0
    for i in range(9):
        if state[i] == 0:
            continue
        for j in range(i + 1, 9):
            if state[j] == 0:
                continue
            if state[i] > state[j]:
                inversions += 1
    return inversions % 2 == 0

def neighbors(state: List[int]) -> List[List[int]]:
    """
    Generate all valid successor states by sliding a tile into the blank.

    Moves: up, down, left, right (when within bounds).

    Args:
        state: Current board as a flat list of 9 ints.

    Returns:
        List of successor boards (each a new list of 9 ints).
    """
    out: List[List[int]] = []

    blank_idx = state.index(0)
    r, c = divmod(blank_idx, 3)

    # (dr, dc) for up, down, left, right
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            swap_idx = nr * 3 + nc
            nxt = state[:]  # copy
            nxt[blank_idx], nxt[swap_idx] = nxt[swap_idx], nxt[blank_idx]
            out.append(nxt)

    return out
    
def manhattan(state: List[int]) -> int:
    """
    Manhattan distance: sum of |dr| + |dc| each tile must move to its goal.

    Args:
        state: Board as list of 9 ints.

    Returns:
        Manhattan distance (h(n) ≥ 0).
    """
    dist = 0
    for i, tile in enumerate(state):
        if tile == 0:
            continue
        r, c = divmod(i, 3)
        gr, gc = divmod(tile - 1, 3)
        dist += abs(r - gr) + abs(c - gc)
    return dist


def linear_conflict(state: List[int]) -> int:
    """
    Linear conflict count for rows + columns.

    A linear conflict occurs when two tiles are in the same row (or column)
    where they both belong, but are in reversed goal order. Each conflict
    forces at least one extra move, so we add 2 per conflict.

    Args:
        state: Board as list of 9 ints.

    Returns:
        Number of conflicts (each will contribute 2 to the heuristic).
    """
    conflicts = 0

    # Row conflicts
    for row in range(3):
        tiles: List[int] = []
        for col in range(3):
            pos = row * 3 + col
            t = state[pos]
            if t != 0 and (t - 1) // 3 == row:  # tile belongs in this row
                tiles.append(t)
        # Count inversions 
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                if tiles[i] > tiles[j]:
                    conflicts += 1

    # Column conflicts
    for col in range(3):
        tiles = []
        for row in range(3):
            pos = row * 3 + col
            t = state[pos]
            if t != 0 and (t - 1) % 3 == col:  # tile belongs in this column
                tiles.append(t)
        # Count inversions 
        for i in range(len(tiles)):
            for j in range(i + 1, len(tiles)):
                if tiles[i] > tiles[j]:
                    conflicts += 1

    return conflicts


def heuristic(state: List[int]) -> int:
    """
    Combined heuristic: Manhattan + (optional) 2 × linear_conflict.

    Args:
        state: Board as list of 9 ints.

    Returns:
        Admissible heuristic value when linear conflict is included with factor 2.
    """
    h = manhattan(state)
    if USE_LINEAR_CONFLICT:
        h += 2 * linear_conflict(state)
    return h

def a_star(start: List[int], goal: List[int] | Tuple[int, ...] = GOAL_STATE) -> Tuple[List[List[int]], Dict[str, int]]:
    """
    Solve the 8-puzzle using A*.

    Nodes are represented by immutable tuples in maps/sets,
    but paths are returned as lists of lists for easy rendering.

    Args:
        start: Initial state as list of 9 ints (0..8).
        goal:  Goal state, defaults to GOAL_STATE.

    Returns:
        (path, meta) where:
          - path: list of states from start → goal (inclusive)
          - meta: {
                'expanded': number of popped nodes,
                'cost':     path cost (number of moves),
                'max_frontier': max size of the priority queue
            }

    Raises:
        ValueError if no solution is found (shouldn’t happen for solvable inputs).
    """
    start_s: State = tuple(start)
    goal_s: State = tuple(goal)

    if start_s == goal_s:
        return [list(start_s)], {'expanded': 0, 'cost': 0, 'max_frontier': 1}

    # Min-heap of (f, g, state, parent)
    frontier: List[Tuple[int, int, State, State | None]] = []
    start_h = heuristic(list(start_s))
    heapq.heappush(frontier, (start_h, 0, start_s, None))

    came_from: Dict[State, State | None] = {}
    g_score: Dict[State, int] = {start_s: 0}
    f_score: Dict[State, int] = {start_s: start_h}

    expanded = 0
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))

        f, g, curr, parent = heapq.heappop(frontier)
        expanded += 1

        if curr == goal_s:
            # Reconstruct path by walking parents back to start
            path: List[List[int]] = []
            node: State | None = curr
            while node is not None:
                path.append(list(node))
                node = came_from.get(node)
            path.reverse()
            return path, {'expanded': expanded, 'cost': g, 'max_frontier': max_frontier}

        # Record parent now that we “visit” curr
        if parent is not None:
            came_from[curr] = parent

        # Expand neighbors
        for nxt_list in neighbors(list(curr)):
            nxt: State = tuple(nxt_list)
            tentative_g = g_score[curr] + 1

            if tentative_g < g_score.get(nxt, float('inf')):
                g_score[nxt] = tentative_g
                h = heuristic(nxt_list)
                f_new = tentative_g + h
                f_score[nxt] = f_new
                # Deterministic tie-break: (f, g, state) ensures stable ordering
                heapq.heappush(frontier, (f_new, tentative_g, nxt, curr))

    raise ValueError("No solution found — the puzzle may be unsolvable.")

if __name__ == "__main__":
    # A small sanity check you can run directly:
    start_state = [1, 2, 3,
                   4, 0, 6,
                   7, 5, 8]
    print("Solvable?", is_solvable(start_state))
    path, meta = a_star(start_state)
    print(f"Moves: {meta['cost']}, expanded: {meta['expanded']}, max_frontier: {meta['max_frontier']}")
    for step in path:
        print(step[0:3], "\n", step[3:6], "\n", step[6:9], "\n")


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
    
   
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
    
    for row_delta, col_delta in moves:
     new_row, new_col = row + row_delta, col + col_delta
        
        # Check if move is within bounds
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            new_blank_pos = new_row * 3 + new_col
        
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
            
            if neighbor_tuple not in g_score or tentative_g < g_score[neighbor_tuple]:
                came_from[neighbor_tuple] = current_tuple
                g_score[neighbor_tuple] = tentative_g
                f_score[neighbor_tuple] = tentative_g + heuristic(neighbor_list)
                
                # Use (f, g, state_tuple) for tie-breaking: prefer lower g, then lexical order
                heapq.heappush(frontier, (f_score[neighbor_tuple], tentative_g, neighbor_tuple, current_tuple))
    
    raise ValueError("No solution found - puzzle may be unsolvable")
