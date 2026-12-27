# nlp.py

""" Natural language processing module"""

# Imports
from pyds.days.day07_dicts.text import remove_quotes_from_tokens as quotes
from pyds.days.day07_dicts.text import tokenize as tk
from pyds.utils.normalize import norm_nfkc

# New tokenizer

def tokenize(text: str) -> list[str]:
  return quotes(tk(normalize(text)))

def normalize(text: str) -> str:
  return norm_nfkc(text)

def split_with_regex(text: str) -> list[str]:
  return []
