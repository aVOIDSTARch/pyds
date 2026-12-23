# test_text.py

""" Test text processing module """

# Imports

import pytest

from pyds.days.day07_dicts.text import (
  STOPWORDS,
  jaccard,
  positions,
  remove_quotes_from_tokens,
  tokenize,
  top_k,
)
from pyds.days.day07_dicts.text import remove_non_alpha_chars as non_alpha
from pyds.days.day07_dicts.text import strip_gutenberg as strip

# Test Data

TEXT_WITH_MARKERS: str = """
some text
some more text
*** START
additional text
*** END
follow up text"""

TEXT_WITHOUT_START_MARKERS: str = """
some text
some more text
no start marker
additional text
*** END
follow up text"""

TEXT_WITHOUT_END_MARKERS: str = """
some text
some more text
*** START
additional text
no end marker
follow up text"""

TOP_K_TEST: list[str] = ["dog", "cat", "bird", "cat", "bird", "bird", "the", "her"]


# test strip gutenberg
def test_strip_gutenberg():
  assert strip(TEXT_WITH_MARKERS) == "additional text"
  with pytest.raises(ValueError):
    strip(TEXT_WITHOUT_END_MARKERS)
  with pytest.raises(ValueError):
    strip(TEXT_WITHOUT_START_MARKERS)

# test swapping the non-alphabetic characters with a space
def test_remove_non_alpha_chars():
  assert non_alpha("abc!def") == "abc def"

# test the tokenization function
def test_tokenize():
  assert tokenize(non_alpha("I don't want to go there!")) == ["i", "don't", "want", "to", "go", "there"]

# test top_k token function
def test_top_k():
  assert top_k(TOP_K_TEST, 2, stopwords=STOPWORDS) == [("bird", 3), ("cat", 2)]
  assert "the" not in {word for word, _ in top_k(TOP_K_TEST, 2)}

# test jaccard function
def test_jaccard():
  assert jaccard({"a", "b", "c"}, {"c", "d", "e"}) == pytest.approx(1 / 5)
  assert jaccard({"a", "b", "c"}, {"f", "d", "e"}) == pytest.approx(0 / 6)
  with pytest.raises(ValueError):
    jaccard(set(), set())

# test position list function
def test_positions():
  assert positions(["the", "dog", "ran", "dog"]) == {"the": [0], "dog": [1, 3], "ran": [2]}

# test quotation removal while leaving contractions intact
def test_remove_quotes_from_tokens() -> list[str]:
  assert remove_quotes_from_tokens(["'test1'", '"test2"']) == ["test1", "test2"]
  assert remove_quotes_from_tokens(["don't"]) == ["don't"]
