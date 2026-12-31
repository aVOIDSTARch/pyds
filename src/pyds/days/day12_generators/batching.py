# batching.py

""" Three different types of batching iterations """

# Imports
from collections import deque
from collections.abc import Sequence, Iterator, Iterable
from itertools import islice
from random import Random

# Data

# Functions

## Sliding window
def sliding_window(items: Iterable[float], k: int) -> Iterator[tuple[float, ...]]:
  if k < 1:
    raise ValueError('The window length must be at least one.')
  it = iter(items)
  window = deque(islice(it, k), maxlen=k)
  if len(window) == k:
      yield tuple(window)
  for item in it:
      window.append(item)
      yield tuple(window)

## Batching
def batches(items: Sequence[float], batch_size: int, *, shuffle: bool = False, seed: int | None = None) -> Iterator[list[float]]:
  # Raise ValueError if batch_size is not greater than 0
  if batch_size <= 0:
    raise ValueError('Batch size must be at least 1')
  # Shuffled if true otherwise return the original Iterable
  prepared_items: list[float] = list(items)
  if shuffle:
    Random(seed).shuffle(prepared_items)
  else:
    prepared_items = list(items)
  # Get starting indexes list for prepared_items using range function
  for index in range(0, len(prepared_items), batch_size):
    yield prepared_items[index:index + batch_size]

## Epoch
def epochs(items: Sequence[float], batch_size: int, n_epochs: int, *, shuffle: bool = False, seed: int = 0) -> Iterator[list[float]]:
  for e in range(0, n_epochs):
    if shuffle:
      yield from batches(items, batch_size, shuffle=True, seed=12 + e)
    else:
      yield from batches(items, batch_size)
