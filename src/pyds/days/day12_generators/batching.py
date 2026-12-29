# batching.py

""" Three different types of batching iterations """

# Imports
from collections.abc import Sequence, Iterator

# Data

# Functions

## Sliding window
def sliding_window(items: Sequence, k: int) -> Iterator[tuple[float, ...]]:
  pass

## Batching
def batches(items:Sequence, batch_size: int, *, shuffle: bool = False, seed: int | None = None) -> Iterator[list[float]]:
  pass

## Epoch
def epochs(items:Sequence, batch_size: int, n_epochs: int, *, shuffle: bool = False, seed: int | None = None) -> Iterator[list[float]]:
  pass
