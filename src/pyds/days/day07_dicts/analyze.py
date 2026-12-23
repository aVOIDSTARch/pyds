# analyze.py

""" Analyze the tokens produced by three Gutenberg Project book files after processing """

# Imports
from collections import Counter

from pyds.days.day07_dicts.text import FILENAMES as FILES
from pyds.days.day07_dicts.text import (
  STOPWORDS,
  read_book,
  remove_non_alpha_chars,
  remove_quotes_from_tokens,
  strip_gutenberg,
  tokenize,
  top_k,
)


# Main Function
def main() -> None:
  book1: str = read_book(FILES["Pride and Prejudice"])
  book2: str = read_book(FILES["Sense and Sensibility"])
  book3: str = read_book(FILES["Frankenstein"])

  all_books: list[str] = [book1, book2, book3]

  all_books_no_guten: list[str] = [strip_gutenberg(book) for book in all_books]

  all_books_tokens: list[list[str]] = [remove_quotes_from_tokens(tokenize(remove_non_alpha_chars(book))) for book in all_books_no_guten]

  top_10_with_stopwords: list[list[Counter[str]]] = [top_k(token_list, 10, stopwords=STOPWORDS) for token_list in all_books_tokens ]

  top_10_without_stopwords: list[list[Counter[str]]] = [top_k(token_list, 10) for token_list in all_books_tokens ]

  print(f"{top_10_with_stopwords} TOP 10 WITH STOPWORDS")
  print(f"{top_10_without_stopwords} TOP 10 WITHOUT STOPWORDS")

if __name__ == "__main__":
  main()
