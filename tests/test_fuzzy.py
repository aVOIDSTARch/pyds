# test_fuzzy.py

"""Test the levenshtein distance module"""

# Imports
from pyds.days.day11_first_class_functions.fuzzy import (
  CATEGORIES,
  MatchResults,
  best_match,
  levenshtein,
  naive_levenshtein,
)

# Test Data
word1: str = "a"
word2: str = "ab"
word3: str = 'lawn'
word4: str = 'flaw'
label1: str = 'ELECTRONICS'

# Test Functions

## Test Naive version of Levenshtein distance algorithm
def test_naive_levenshtein() -> None:
  assert naive_levenshtein(word1, word2) == 1
  assert naive_levenshtein(word4, word3) == 2

## Test memoized version of Levenshtein distance algorithm
def test_levenshtein() -> None:
  assert levenshtein(word1, word2) == 1
  assert levenshtein(word4, word3) == 2

## Test Best Match Fuzzy Function
  assert best_match(label1,CATEGORIES) == MatchResults("electronics", 0)
