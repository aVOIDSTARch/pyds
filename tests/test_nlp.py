# test_nlp.py

""" Tests the library of functions that I will use to process text for natural language processing"""

# Imports
from pyds.days.day09_unicode.nlp import tokenize

# Dictionary for Test Case Values
CASES: dict[str, tuple[str, list[str]]] = {
  "punctuation": (
    "Hello, world!", ["hello", "world"]
  ),
  "contractions": (
    "Don't stop", ["don't", "stop"]
  ),
  "curly_apostrophe": (
    "Don\u2019t", ["don't"]
  ),
  "case_folding_no_lower": (
    "STRASSE Straße", ["strasse", "strasse"]
  ),
  "NKFC": (
    "\ufb01ne", ["fine"]
  ),
  "composed_decomposed": (
    "caf\u00e9 cafe\u0301", ["cafe", "cafe"]
  ),
  "quotation": (
    "'quoted' rock'n'roll", ["quoted", "rock'n'roll"]
  ),
  "empty": (
    "", []
  ),
  "whitespace": (
    "  \t\n", []
  ),
}

# Test the Natural Language Processing against the test dictionary
def test_nlp() -> None:
  for name, (raw, expected) in CASES.items():
    assert tokenize(raw) == expected, f"case {name!r}: {raw!r}"
