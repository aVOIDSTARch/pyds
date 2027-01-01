# fuzzy.py

"""Levenshtein Distance functions"""

# Imports
from collections.abc import Sequence
from functools import cache
from typing import NamedTuple

from pyds.utils.normalize import norm_nfc


# Shared Data
class MatchResults(NamedTuple):
  choice: str | None
  distance: int

CATEGORIES: Sequence[str] = ["electronics", "books", "clothing", "home & garden", "toys", "groceries", "sports"]

# Functions

## Insert a character in a string
def naive_lev_insert_char(word_a: str, word_b: str) -> int:
  return naive_levenshtein(word_a, word_b[1:]) + 1

## Delete a character in a string
def naive_lev_delete_char(word_a: str, word_b: str) -> int:
  return naive_levenshtein(word_a[1:], word_b) + 1

## Substitute a character in a string
def naive_lev_substitute_char(word_a: str, word_b: str) -> int:
  return naive_levenshtein(word_a[1:], word_b[1:]) + (word_a[0] != word_b[0])

## Naive implementation of a Levenshtein distance calculator
def naive_levenshtein(a: str, b: str) -> int:
  # Check to see if either string is empty and return the other one's length as the value
  if not a:
    return len(b)
  if not b:
    return len(a)

  # Return the minimum of the recursive calls amongst three possible functions
  return min(
    # Substitution
    naive_lev_substitute_char(a, b),
    # Deletion
    naive_lev_delete_char(a, b),
    # Insertion
    naive_lev_insert_char(a, b)
    )

# Levenshtein with memoization
def levenshtein(a: str, b: str) -> int:
    @cache
    def d(i: int, j: int) -> int:
        """Distance between a[i:] and b[j:]."""
        if i == len(a):              # a has run out
            return len(b) - j        # insert what's left of b
        if j == len(b):              # b has run out
            return len(a) - i        # delete what's left of a

        cost = 0 if a[i] == b[j] else 1
        return min(
            d(i + 1, j) + 1,         # delete: move along a only
            d(i, j + 1) + 1,         # insert: move along b only
            d(i + 1, j + 1) + cost,  # keep/substitute: move along both
        )

    return d(0, 0)                   # start at the front of both words

# Normalize a label for fuzzy search
def normalize_label(text: str) -> str:
  norm_text: str = norm_nfc(text).casefold()
  return  " ".join(norm_text.split())

# Get Minimum Distance MatchResults
def min_dist_match(match_list: list[MatchResults]) -> MatchResults:
  return min(match_list, key=lambda result: result.distance)

# Fuzzy search matching function
def best_match(label: str, choices: Sequence[str], max_distance: int = 2) -> MatchResults:
  word_distances: list[MatchResults] = [MatchResults(word, levenshtein(normalize_label(label), word)) for word in choices]
  if min_dist_match(word_distances).distance > max_distance:
    return MatchResults(None, min_dist_match(word_distances).distance)
  else:
    return min_dist_match(word_distances)
