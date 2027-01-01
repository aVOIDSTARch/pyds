# test_batching.py

# Imports
import itertools

import pytest

from pyds.days.day12_generators.batching import batches, epochs, sliding_window

# Testing Data
data: list[float] = [number for number in range(1, 10)]
# Testing Functions

## Test Sliding Window
def test_sliding_window() -> None:
  assert [window for window in sliding_window([1, 2, 3, 4], 2)] == [(1, 2), (2, 3), (3, 4)]
  assert [window for window in sliding_window([1, 2, 3], 3)] == [(1, 2, 3)]
  assert [window for window in sliding_window([1, 2], 3)] == []
  assert list(itertools.islice(sliding_window(itertools.count(), 3), 3)) == [(0, 1, 2), (1, 2, 3), (2, 3, 4)]
  with pytest.raises(ValueError):
    next(sliding_window([1, 2, 3], 0))

# Test batches
def test_batches() -> None:
  assert [batch for batch in batches([1, 2, 3, 4, 5, 6], 2)] == [[1, 2], [3, 4], [5, 6]]
  assert list(batches(data, 4, shuffle=True, seed=12)) == list(batches(data, 4, shuffle=True, seed=12))
  assert list(batches(data, 4, shuffle=True, seed=12)) != list(batches(data, 4, shuffle=True, seed=10))

# Test Epochs
def test_epochs() -> None:
  assert len([epoch for epoch in epochs(range(1000), 32, 5)]) == 160
  epochs_list: list[list[float]] = [epoch for epoch in epochs(range(1000), 32, 5, shuffle=True, seed=12)]
  assert epochs_list[0][0] != epochs_list[1][0]
