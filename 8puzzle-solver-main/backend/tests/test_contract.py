"""
Contract Tests for Solver Core Module

This module tests that the required function signatures exist and are callable.
These tests verify the interface contract without testing implementation.
"""

import pytest
from typing import get_type_hints, get_origin, get_args
from solver_core import is_solvable, neighbors, manhattan, a_star


def test_is_solvable_signature():
    """Test that is_solvable has the correct signature."""
    hints = get_type_hints(is_solvable)
    
    # Check parameter type
    assert 'state' in hints
    assert get_origin(hints['state']) is list
    assert get_args(hints['state'])[0] is int
    
    # Check return type
    assert hints['return'] is bool


def test_neighbors_signature():
    """Test that neighbors has the correct signature."""
    hints = get_type_hints(neighbors)
    
    # Check parameter type
    assert 'state' in hints
    assert get_origin(hints['state']) is list
    assert get_args(hints['state'])[0] is int
    
    # Check return type
    assert get_origin(hints['return']) is list
    assert get_origin(get_args(hints['return'])[0]) is list


def test_manhattan_signature():
    """Test that manhattan has the correct signature."""
    hints = get_type_hints(manhattan)
    
    # Check parameter type
    assert 'state' in hints
    assert get_origin(hints['state']) is list
    assert get_args(hints['state'])[0] is int
    
    # Check return type
    assert hints['return'] is int


def test_a_star_signature():
    """Test that a_star has the correct signature."""
    hints = get_type_hints(a_star)
    
    # Check parameter types
    assert 'start' in hints
    assert get_origin(hints['start']) is list
    assert get_args(hints['start'])[0] is int
    
    assert 'goal' in hints
    assert get_origin(hints['goal']) is list
    assert get_args(hints['goal'])[0] is int
    
    # Check return type
    assert get_origin(hints['return']) is tuple
    return_args = get_args(hints['return'])
    assert len(return_args) == 2
    assert get_origin(return_args[0]) is list  # steps
    assert get_origin(return_args[1]) is dict  # meta


def test_functions_raise_not_implemented():
    """Test that all functions raise NotImplementedError."""
    test_state = [1, 2, 3, 4, 5, 6, 7, 8, 0]
    
    with pytest.raises(NotImplementedError, match="Student implementation required"):
        is_solvable(test_state)
    
    with pytest.raises(NotImplementedError, match="Student implementation required"):
        neighbors(test_state)
    
    with pytest.raises(NotImplementedError, match="Student implementation required"):
        manhattan(test_state)
    
    with pytest.raises(NotImplementedError, match="Student implementation required"):
        a_star(test_state)


def test_a_star_default_goal():
    """Test that a_star uses the correct default goal."""
    test_state = [1, 2, 3, 4, 5, 6, 7, 8, 0]
    
    with pytest.raises(NotImplementedError, match="Student implementation required"):
        a_star(test_state)  # Should use default goal
    
    with pytest.raises(NotImplementedError, match="Student implementation required"):
        a_star(test_state, [1, 2, 3, 4, 5, 6, 7, 8, 0])  # Explicit goal
