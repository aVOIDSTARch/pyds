# Day 9: Strings, Unicode, f-strings, and regular expressions

Expands the syllabus's Day 9 brief. Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** replace Day 7's crude tokenizer with one that survives real text, and understand *why* it has to be this careful: in Unicode, two strings can look identical and still compare unequal. That one fact causes a large share of NLP preprocessing bugs.

**Honest time estimate:** reading ~35 min, project ~40 min (5 warm-up + 10 tests first + 15 code + 10 rerun Day 7 and Notes). Code goes in `src/pyds/nlp.py` and `tests/test_nlp.py`. Notes go in `days/day9_strings/Notes.md`.

**Process change, based on Days 6 to 8:** in each of the last three days, a bug survived because the tests were written last, or not at all. Today the tests come **first**, in Part A. Write them, watch them fail, then write the code.

---

## 1. Reading (≈35 min)

1. **Fluent Python 2e, [ch. 4 "Unicode Text Versus Bytes"](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch04.html)** (25 min). Read *Character Issues*; *Byte Essentials* (skim); *Handling Text Files* (skim the encoding defaults; that's why you always pass `encoding="utf-8"`); **all of *Normalizing Unicode for Reliable Comparisons*** (including *Case Folding* and *Extreme "Normalization": Taking Out Diacritics*); and the opening of *The Unicode Database*. Skip the codec internals and the dual-mode APIs.
2. **[Regular Expression HOWTO](https://docs.python.org/3/howto/regex.html)** (10 min). Read *Simple Patterns* (character classes, repetition) and *Using Regular Expressions* through `findall`. Skip *Modifying Strings* and beyond.
3. **Reference only, as needed:** Python Tutorial [§7.1 Fancier Output Formatting](https://docs.python.org/3/tutorial/inputoutput.html#fancier-output-formatting) for f-strings. You've used most of it already; Part 0 fills the gaps.

### 1.1 Java map

| Python | Java | Note |
| --- | --- | --- |
| `str` is a sequence of **code points** | `String` is UTF-16 **code units** | `len("😀")` is 1 in Python and 2 in Java. Python's model is cleaner |
| `bytes` | `byte[]` | Text ↔ bytes only through an explicit `.encode()` / `.decode()` |
| `unicodedata.normalize("NFC", s)` | `Normalizer.normalize(s, Form.NFC)` | Same four forms: NFC, NFD, NFKC, NFKD |
| `s.casefold()` | none built in (`toLowerCase` is not case folding) | Aggressive lowercase for *comparison*: `"Straße".casefold() == "strasse"` |
| `re.compile(...)`, `findall` | `Pattern.compile`, `Matcher` | `findall` returns a list of strings; no matcher loop needed |
| `r"\d+"` raw string | `"\\d+"` | Raw strings stop Python interpreting backslashes, so the regex sees them |
| f-strings | `String.format` / `formatted()` | Formatting is inline: `f"{x:.2f}"` |

### 1.2 The three Unicode traps that break tokenizers

1. **The same text, different code points.** `"café"` can be stored as 4 code points (`é` = U+00E9) or 5 (`e` + combining acute U+0301). They render identically, compare **unequal**, and count as different words in your `Counter`. **NFC normalization** composes them into the same form.
2. **Compatibility characters.** The ligature `ﬁ` (one code point, common in PDF-extracted text), full-width `Ｆｕｌｌ` (common in East Asian sources) and superscript `²` all "mean" ordinary characters. **NFKC** goes further than NFC and maps them to `fi`, `Full`, `2`. It's lossy (x² becomes x2), which is why it's for *matching*, not for display.
3. **Typographic punctuation.** Gutenberg and most modern text use the curly apostrophe `’` (U+2019), not `'`. Day 7's tokenizer split "don’t" into "don" and "t"; a naive fix that only handles `'` misses every curly one. No normalization form converts `’` to `'`. You have to do it yourself.

---

## 2. Project (≈40 min)

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

```
a = "caf\u00e9"; b = "cafe\u0301"
a == b, len(a), len(b)
import unicodedata
unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)
"Straße".lower(), "Straße".casefold()
unicodedata.normalize("NFKC", "ﬁ x² Ｆｕｌｌ")
len("😀"), len("🇺🇸")
"don\u2019t".split("'")
f"{1234567:,}", f"{'x'!r}", f"{(n := 5)=}"
len(r"\n"), len("\n")
```
Explain each miss in one sentence. The flag emoji line is a good one to get wrong.

### Part A: tests first (10 min)

In `tests/test_nlp.py`, write a list of `(raw_text, expected_tokens)` pairs and **one** test that loops over them and asserts `tokenize(raw) == expected` for each, with the failing input in the assertion message so you know *which* case failed. (Day 15 replaces this loop with `pytest.mark.parametrize`. Use it now if you like.)

Your cases must cover, at minimum:

| Input | Expected tokens | What it tests |
| --- | --- | --- |
| `"Hello, world!"` | `["hello", "world"]` | punctuation dropped |
| `"Don't stop"` | `["don't", "stop"]` | contraction kept |
| `"Don\u2019t"` | `["don't"]` | curly apostrophe → straight, then kept |
| `"STRASSE Straße"` | `["strasse", "strasse"]` | case folding, not lowercasing |
| `"\ufb01ne"` (the ﬁ ligature + "ne") | `["fine"]` | NFKC |
| `"caf\u00e9 cafe\u0301"` | two **equal** tokens | composed vs decomposed |
| `"'quoted' rock'n'roll"` | `["quoted", "rock'n'roll"]` | quote marks around a word are **not** contractions |
| `""` and `"  \t\n"` | `[]` | empty and whitespace-only |

Add **two cases of your own** that you think will break your tokenizer, and say why in a comment. Then add one more test: `normalize` is **idempotent**, meaning `normalize(normalize(s)) == normalize(s)`, on a messy string mixing all of the above.

Run pytest. Everything should fail with an `ImportError`. That's the starting point.

### Part B: `pyds.nlp` (from the brief, 15 min)

**B1. `normalize(text: str) -> str`.** Steps, in this order:
1. NFKC-normalize.
2. Replace curly apostrophes with `'`. Handle at least U+2019 and U+2018. Use `str.maketrans` + `str.translate`, which do many single-character replacements in one pass.
3. Case-fold.
4. NFKC-normalize **again**.

Step 4 looks redundant, and the Notes question is why it isn't. Try `ascii("\u01f0".casefold())` (ǰ, J with caron) in a REPL: case folding can turn one precomposed character into a letter plus a combining mark, and that output is no longer in normalized form. Unicode's own matching recipe (NFKC_Casefold) has the same shape.

**B2. `tokenize(text: str) -> list[str]`.** Normalize, then extract the tokens with **one compiled regex** and `findall`. Building blocks, pattern yours:
- **A letter**, in any alphabet, is written `[^\W\d_]` in Python's `re`. Read it as "a word character that is not a digit and not an underscore": `\w` includes digits and `_`, so you subtract them.
- **A word** is one or more letters.
- **A contraction** is a word, followed by **zero or more** groups of "an apostrophe followed by one or more letters". A non-capturing group `(?:...)` lets you repeat that unit with `*` without changing what `findall` returns.
- Because the apostrophe must be *followed* by letters, a quote mark at the start or end of a word can never be part of a token. That's how `'quoted'` loses its quotes and `rock'n'roll` stays whole.
- Compile it **once**, at module level (`TOKEN_RE = re.compile(r"...")`), and use a raw string.

Digits are not tokens in today's rule. Note that as a limitation, along with one real NLP task where that would be wrong.

### Part C: what changed on real text (10 min, Notes)

Rerun your Day 7 `analyze.py` on the three novels, once with Day 7's tokenizer and once with today's (import both; don't delete Day 7's).
1. For *Pride and Prejudice*: how many tokens and how many **distinct** tokens does each tokenizer produce? **Predict the direction of both changes first.** Which way should the distinct count move when contractions stop splitting (do "don" and "t" disappear as separate words)? And which way when curly and straight apostrophes merge?
2. Find three tokens that exist under one tokenizer but not the other, using set difference (Day 7). Explain each one.
3. Do the B2/B3 Jaccard values from Day 7 change? By how much? One sentence on whether the change is big enough to alter any conclusion.

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run python days/day7_dicts/analyze.py      # or wherever your Day 7 script lives
```
All pass or run. Paste the output into Notes. Make one commit for Day 9.

### Stretch

- **S1.** Add `strip_accents(text: str) -> str` (NFD, then drop combining marks with `unicodedata.combining`), as in Fluent Python's "Extreme normalization". Add it as an *option* to `tokenize`, not a default. Name a language where stripping accents destroys meaning.
- **S2.** Turkish dotted İ: what is `"İ".casefold()`, and how many code points does it have? Why does this mean `casefold` alone isn't locale-correct?
- **S3.** Time Day 7's tokenizer against today's on *Pride and Prejudice* with `timeit`. Is the regex version faster or slower? Guess first.

---

## 3. Project references

- [`unicodedata.normalize`](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize), [`unicodedata.name`](https://docs.python.org/3/library/unicodedata.html#unicodedata.name) (handy for inspecting a mystery character), [`unicodedata.combining`](https://docs.python.org/3/library/unicodedata.html#unicodedata.combining) (S1)
- [`str.casefold`](https://docs.python.org/3/library/stdtypes.html#str.casefold), [`str.maketrans`](https://docs.python.org/3/library/stdtypes.html#str.maketrans), [`str.translate`](https://docs.python.org/3/library/stdtypes.html#str.translate)
- [`re` module](https://docs.python.org/3/library/re.html): [syntax](https://docs.python.org/3/library/re.html#regular-expression-syntax) (`[...]`, `[^...]`, `\w`, `\W`, `\d`, `+`, `*`, `(?:...)`), [`re.compile`](https://docs.python.org/3/library/re.html#re.compile), [`Pattern.findall`](https://docs.python.org/3/library/re.html#re.Pattern.findall); [Regex HOWTO](https://docs.python.org/3/howto/regex.html); [raw strings and the backslash plague](https://docs.python.org/3/howto/regex.html#the-backslash-plague)
- Unicode escapes in string literals (`"\u2019"`): [string and bytes literals](https://docs.python.org/3/reference/lexical_analysis.html#string-and-bytes-literals)
- [f-strings](https://docs.python.org/3/reference/lexical_analysis.html#f-strings), including the `=` specifier; [format spec mini-language](https://docs.python.org/3/library/string.html#format-specification-mini-language)
- [Unicode HOWTO](https://docs.python.org/3/howto/unicode.html) (background, optional)
- Sets for Part C: [set difference](https://docs.python.org/3/library/stdtypes.html#frozenset.difference)
- pytest: [assertion messages](https://docs.pytest.org/en/stable/how-to/assert.html); optionally [`pytest.mark.parametrize`](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## 4. Common failure to expect

Testing with the characters you can type. If every test string came off your keyboard, none of them contains a curly apostrophe, a decomposed accent or a ligature, and the tests pass on exactly the inputs that never cause trouble. Write the awkward characters as `\u` escapes in the test file, so the test says *exactly* which code point it's checking. An `é` you pasted in might be either of the two forms from §1.2, and you can't tell by looking.

## To submit

Say "Submit Day 9". Notes.md (in `days/day9_strings/`): minutes per part; Part 0 predictions vs actuals; your two breaking test cases and why; why B1 needs step 4 (with the ǰ example); the digits limitation; Part C's counts, predictions, three tokens and the Jaccard comparison; the four command outputs; what broke; one doubt.
