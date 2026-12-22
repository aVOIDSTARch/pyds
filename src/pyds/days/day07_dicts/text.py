# analyze.py


""" File to handle text processing """

# imports
from collections import Counter, defaultdict
from pathlib import Path

# Open and scrape file
DATA_DIR: Path = Path(__file__).parent / "data"
filenames: dict[str, str] = {"Pride and Prejudice": "pg1342.txt",
                    "Sense and Sensibility": "pg161.txt",
                    "Frankenstein": "pg84.txt"}

# import book text into str variable
def read_book(filename: str) -> str:
    """Return the full text of a file in this day's data/ folder."""
    return (DATA_DIR / filename).read_text(encoding="utf-8")

# stop words set
STOPWORDS = frozenset(["the", "and", "to", "of", "a", "i", "in", "was", "her", "it", "that", "he", "his", "she", "you", "not", "be", "as", "had", "with", "for", "but", "is", "at", "my", "him", "on", "me", "have", "so", "by", "all", "which", "this", "from", "they", "were", "been", "an", "there", "would", "or", "what", "could", "no", "very", "their", "one", "will", "said", "them", "mr", "mrs"])

# strip the gutenberg encapsulation from the text file
def strip_gutenberg(text: str) -> str:
    # get starting index
    working_index: int = text.find("*** START")
    if working_index == -1:
      raise ValueError("No starting marker detected")
    starting_index: int = text.find("\n", working_index) + 1
    # get ending index
    working_index = text.find("*** END")
    if working_index == -1:
      raise ValueError("No ending marker detected")
    ending_index: int = working_index - 1
    # return just the book text itself NOT the encapsulation from Project Gutenberg
    return text[starting_index:ending_index]

# remove non-alphabetic characters from text except quotation marks
def remove_non_alpha_chars(text: str) -> str:
  result: str = ""
  for char in text:
    if char == "'" or char == '"':
      result+= char
    else:
      if char.isalpha():
        result += char
      else:
        result += " "
  return result

# remove quotations not inside contractions
def remove_quotes_from_tokens(tokens: list[str]) -> list[str]:
  results_first_pass: list[str] = []
  results_second_pass: list[str] = []
  new_token: str = ""

  for token in tokens:
    if token.startswith(('"', "'")):
      new_token = token[1:]
      results_first_pass.append(new_token)
    else:
      results_first_pass.append(token)

  for token in results_first_pass:
    if token.endswith(("'", '"')):
      new_token = token[:-1]
      results_second_pass.append(new_token)
    else:
      results_second_pass.append(token)

  return results_second_pass

# tokenize text
def tokenize(text: str) -> list[str]:
    lc_text: str = text.lower()
    char_only_text: str = remove_non_alpha_chars(lc_text)
    # return a list of tokens split on the whitespace
    return char_only_text.split()

# find the top k-amount of words in a text string that is only alpha and whitespace
def top_k(tokens: list[str], k: int, *, stopwords: frozenset[str] = frozenset()) -> list[tuple[str, int]]:
    # create a Counter object with only teh tokens not in frozen words list
    counts: Counter[str] = Counter(tokens)
    # remove stopwords
    for count in counts:
      if count[0] in stopwords:
        del count
    # return k-amount of most common words
    return counts.most_common(k)

# calculate the Jaccard percentage of two sets of words
def jaccard(a: set[str], b: set[str]) -> float:
  if a == set() and b == set():
    raise ValueError("Comparing two empty sets has no useful meaning")
  else:
    return len(a & b) / len(a | b)

# return a dict of the words as keys and the index of the location of every time the token appears
def positions(tokens: list[str]) -> dict[str, list[int]]:
    # create defaultdict to hold the values
    locations: defaultdict[str,list[int]] = defaultdict(list)
    # traverse the list of tokens and record the index of each occurrence of the word
    for word_num, word in enumerate(tokens):
        locations[word] += [word_num]
    # return the result as a dict oer user expectations
    return dict(locations)
