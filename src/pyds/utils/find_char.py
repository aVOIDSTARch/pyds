# find_char.py

# Import
import sys
import unicodedata

START, END = ord(' '), sys.maxunicode + 1

# Search for unicode characters by partial name
def find(*query_words: *tuple[str], start: int = START, end: int = END) -> None:
  query = {w.upper() for w in query_words}
  for code in range(start, end):
    char = chr(code)
    name = unicodedata.name(char, None)
    if name and query.issubset(name.split()):
      print(f'U+{code:04X}\t{char}\t{name}')


def main(words: list[str]) -> None:
  if words:
    find(*words)
  else:
    print('Please provide words to find.')


if __name__ == '__main__':
  main(sys.argv[1:])
