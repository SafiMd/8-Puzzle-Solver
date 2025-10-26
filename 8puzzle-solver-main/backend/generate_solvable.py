#!/usr/bin/env python3
"""
Generate Solvable 8-Puzzle Boards

This utility generates random solvable 8-puzzle boards for testing and demonstration.
"""

import random
import sys
from typing import List
from solver_core import is_solvable


def generate_random_board() -> List[int]:
    """
    Generate a random solvable 8-puzzle board.
    
    Returns:
        Random solvable board as list of 9 integers
    """
    # Generate random permutation of 0-8
    board = list(range(9))
    random.shuffle(board)
    
    # Keep shuffling until we get a solvable board
    while not is_solvable(board):
        random.shuffle(board)
    
    return board


def main():
    """Generate and print random solvable boards"""
    if len(sys.argv) > 1:
        try:
            count = int(sys.argv[1])
        except ValueError:
            print("Usage: python generate_solvable.py [count]")
            sys.exit(1)
    else:
        count = 1
    
    print(f"Generating {count} solvable 8-puzzle board(s):")
    print()
    
    for i in range(count):
        board = generate_random_board()
        print(f"Board {i+1}: {board}")
        
        # Print in 3x3 format
        for row in range(3):
            print(" ".join(str(x) if x != 0 else "." for x in board[row*3:(row+1)*3]))
        print()


if __name__ == "__main__":
    main()
