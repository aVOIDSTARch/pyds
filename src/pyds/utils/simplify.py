# simplify.py

# Imports
import string
import unicodedata


# Remove all diacritic marks
def shave_marks(txt: str) -> str:
  """Remove all diacritic marks"""
  norm_txt = unicodedata.normalize('NFD', txt)
  shaved = ''.join(c for c in norm_txt
    if not unicodedata.combining(c))
  return unicodedata.normalize('NFC', shaved)

# Remove diacritic marks from latin base characters only
def shave_marks_latin(txt: str) -> str:
  """Remove all diacritic marks from Latin base characters"""
  norm_txt = unicodedata.normalize('NFD', txt)
  latin_base = False
  preserve = []
  shaved: str = ""
  for c in norm_txt:
    if unicodedata.combining(c) and latin_base:
      continue # ignore diacritic on Latin base char
    preserve.append(c)
    # if it isn't a combining char, it's a new base char
    if not unicodedata.combining(c):
      latin_base = c in string.ascii_letters
      shaved = ''.join(preserve)
  return unicodedata.normalize('NFC', shaved)


# Normalize western and Windows specific characters

single_map = str.maketrans("""‚ƒ„ˆ‹‘’“”•–—˜›""",
"""'f"^<''""---~>""")
multi_map = str.maketrans({
    '€': 'EUR',
    '…': '...',
    'Æ': 'AE',
    'æ': 'ae',
    'Œ': 'OE',
    'œ': 'oe',
    '™': '(TM)',
    '‰': '<per mille>',
    '†': '**',
    '‡': '***',
    })

# Use this to handle the two types of inputs the function can handle
translation: dict[int, str | int] = {}
translation.update(multi_map)
translation.update(single_map)

# Remove Windows characters
def dewinize(txt: str) -> str:
    """Replace Win1252 symbols with ASCII chars or sequences"""
    return txt.translate(translation)

# Remove western specific characters
def asciize(txt: str) -> str:
    no_marks = shave_marks_latin(dewinize(txt))
    no_marks = no_marks.replace('ß', 'ss')
    return unicodedata.normalize('NFKC', no_marks)
