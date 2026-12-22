# normeq.py

"""
Utility functions for normalized Unicode string comparison.
Using Normal Form C, case sensitive:
>>> s1 = 'café'
>>> s2 = 'cafe\u0301'
>>> s1 == s2
False
>>> nfc_equal(s1, s2)
True
Normalizing Unicode for Reliable Comparisons | 143>>> nfc_equal('A', 'a')
False
Using Normal Form C with case folding:
>>> s3 = 'Straße'
>>> s4 = 'strasse'
>>> s3 == s4
False
>>> nfc_equal(s3, s4)
False
>>> fold_equal(s3, s4)
True
>>> fold_equal(s1, s2)
True
>>> fold_equal('A', 'a')
True
"""

# Imports
from unicodedata import normalize

from pyds.utils.simplify import asciize

# Wrapper for Normalize Functions for convenience and clarity

## NFC Wrapper
def norm_nfc(text: str) -> str:
    return normalize('NFC', asciize(text))

## NFkC Wrapper
def norm_nfkc(text: str) -> str:
    return normalize('NFKC', asciize(text))

# Compare normalization and case folding results for two strings

## Compare NFC normalized strings
def is_nfc_equal(str1: str, str2: str) -> bool:
    return normalize('NFC', str1) == normalize('NFC', str2)

## Compare NFKC normalized strings
def is_nfkc_equal(str1: str, str2: str) -> bool:
    return normalize('NFKC', str1) == normalize('NFC', str2)

## Compare NFC normalized and AND case folded strings
def is_fold_nfc_equal(str1: str, str2: str) -> bool:
    return (normalize('NFC', str1).casefold() ==
        normalize('NFC', str2).casefold())

## Compare NFKC normalized and AND case folded strings
def is_fold_nfkc_equal(str1: str, str2: str) -> bool:
    return (normalize('NFKC', str1).casefold() ==
        normalize('NFKC', str2).casefold())
