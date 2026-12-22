# Day 7: Dicts, sets, hashing, Counter and defaultdict

Expands the syllabus's Day 7 brief. Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** count, group and compare with Python's hash-based containers, and understand why they are fast and what they refuse to store. You'll apply them to three real novels: the most frequent words in each, and how similar their vocabularies are.

**Honest time estimate:** reading ~35 min, project ~40 min (5 warm-up + 25 code and tests + 10 run and Notes). It's 10 minutes over the box because real data takes setup. Code goes in `src/pyds/text.py` and `tests/test_text.py`. The script and Notes go in `days/day7_dicts/`.

**Scaffolding note:** after Day 6, each function below comes with its *steps* in plain English. Turning steps into code is today's skill. If a step is unclear, ask about that step. Don't ask for the code.

---

## 1. Reading (≈35 min)

1. **Fluent Python 2e, [ch. 3 "Dictionaries and Sets"](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch03.html)** (25 min). Read *Modern dict Syntax* (skim the comprehensions part; it's Day 8); *Overview of Common Mapping Methods*; *Automatic Handling of Missing Keys* (`setdefault`, `defaultdict`, `__missing__`); *Variations of dict*, for `Counter`; *Set Theory*; and *Practical Consequences of How dict Works* and *... How Sets Work*. Skip *Pattern Matching with Mappings*, *Immutable Mappings* and *Dictionary Views*, which you can come back to.
2. **Python Tutorial [§5.4 Sets](https://docs.python.org/3/tutorial/datastructures.html#sets) and [§5.5 Dictionaries](https://docs.python.org/3/tutorial/datastructures.html#dictionaries)** (5 min).
3. **[`collections.Counter`](https://docs.python.org/3/library/collections.html#collections.Counter) and [`collections.defaultdict`](https://docs.python.org/3/library/collections.html#collections.defaultdict)** (5 min). Read the method lists, especially `most_common` and what it says about ties.

### 1.1 Java map

| Python | Java | Note |
| --- | --- | --- |
| `dict` | `LinkedHashMap` | Keeps insertion order (guaranteed since 3.7). O(1) average lookup |
| `set` | `HashSet` | `&` intersection, `\|` union, `-` difference, `^` symmetric difference |
| `frozenset` | `Set.copyOf(...)` | Immutable, so it's hashable and can be a dict key or a set element |
| `Counter` | `Map<String, Integer>` + `merge(k, 1, Integer::sum)` | Counting is one constructor call |
| `defaultdict(list)` | `map.computeIfAbsent(k, x -> new ArrayList<>())` | Creates the missing value **on read**, not only on write |
| `d.get(k, 0)` | `getOrDefault(k, 0)` | `d[k]` raises `KeyError`; it doesn't return `null` |
| `__hash__` / `__eq__` | `hashCode` / `equals` | The same contract: equal objects must have equal hashes |
| Only hashable keys | Any object as a key | Python refuses lists as keys. Java lets you use a mutable key, then silently loses it when it changes |

### 1.2 Hashing in three sentences
A dict or set stores each key in a slot chosen from `hash(key)`. So lookup doesn't scan; it jumps to the slot, which makes `x in some_set` O(1) on average while `x in some_list` is O(n). The price is that **keys must be hashable**: their hash must never change, which in practice means immutable (`str`, `int`, `tuple` of hashables, `frozenset`), and objects that compare equal must hash equal (which is why `1`, `1.0` and `True` are the *same* key).

---

## 2. Data setup (5 min)

From the repo root, download three public-domain novels from Project Gutenberg into `days/day7_dicts/data/`:

| File | Book | Gutenberg URL |
| --- | --- | --- |
| `pg1342.txt` | Austen, *Pride and Prejudice* | https://www.gutenberg.org/cache/epub/1342/pg1342.txt |
| `pg161.txt` | Austen, *Sense and Sensibility* | https://www.gutenberg.org/cache/epub/161/pg161.txt |
| `pg84.txt` | Shelley, *Frankenstein* | https://www.gutenberg.org/cache/epub/84/pg84.txt |

```
mkdir -p days/day7_dicts/data
curl -L -o days/day7_dicts/data/pg1342.txt https://www.gutenberg.org/cache/epub/1342/pg1342.txt
```
(Repeat for the other two.) Then **add `days/*/data/` to `.gitignore`**. Data files don't belong in git; the download commands in your Notes are the reproducible record.

**Look before you code (Addition, a habit for every dataset from now on):** run `head -40` on one file and `grep -n '^\*\*\* ' days/day7_dicts/data/pg1342.txt`. Each file wraps the book in Project Gutenberg boilerplate, between a line starting `*** START OF` and one starting `*** END OF`. Copy both marker lines from *your* file into Notes. If your files differ from that description, trust the file, not this spec.

---

## 3. Project (≈40 min)

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

```
{1: "a", 1.0: "b", True: "c"}
type({})
{[1, 2]: "x"}
hash((1, [2]))
d = {"a": 1}; d.get("z"), d.get("z", 0)
from collections import Counter, defaultdict
Counter("mississippi").most_common(2)
dd = defaultdict(list); dd["x"]; dict(dd)
```
Explain each miss in one sentence. The first line is the hashing rule from §1.2 in action.

### Part A: `pyds.text` (from the brief, 25 min)

All typed, all strict-mypy clean. Steps in plain English, code yours:

**A1. `strip_gutenberg(text: str) -> str`.** It returns only the book text.
1. Find where the start marker begins (`str.find`). Find where the end marker begins.
2. If either is missing, raise `ValueError` with a message.
3. The book starts on the line *after* the start marker, so find the end of that marker's line.
4. Return the slice from there up to the end marker.

**A2. `tokenize(text: str) -> list[str]`.** Use today's crude rule; Day 9 replaces it with a proper tokenizer.
1. Lowercase the text.
2. Replace every character that is *not* a letter (`str.isalpha`) with a space.
3. Split on whitespace.

So `"Hello, world! Don't."` → `["hello", "world", "don", "t"]`. Yes, "don't" breaks in two. Note that in Notes as a known limitation.

**A3. `top_k(tokens: list[str], k: int, *, stopwords: frozenset[str] = frozenset()) -> list[tuple[str, int]]`.**
1. Count every token that isn't in `stopwords`, with a `Counter`.
2. Return the k most common as `(word, count)` pairs.

Why is the default `frozenset()` and not `set()`? Day 5's mutable-default rule says why. Write the answer as a comment.

**A4. `jaccard(a: set[str], b: set[str]) -> float`.** Jaccard similarity is |A ∩ B| / |A ∪ B|: shared items divided by all distinct items. It's 1.0 for identical sets and 0.0 for disjoint ones. Worked example: A = {a, b}, B = {b, c} gives ∩ = {b} and ∪ = {a, b, c}, so 1/3. **You decide** what two empty sets return (the formula gives 0/0), and document the choice.

**A5. `positions(tokens: list[str]) -> dict[str, list[int]]`.** This is an inverted index, the core of every search engine: word → every position it occurs at.
1. Make a `defaultdict(list)`.
2. Walk the tokens **with their index** (Day 5: `enumerate`) and append each index to its word's list.
3. Return it as a plain `dict`. Why convert? Because of what you predicted in Part 0's last line: a `defaultdict` creates keys on *read*, which surprises callers.

**A6. `tests/test_text.py`:** write **synthetic** inputs only. Unit tests must never depend on downloaded files.
- `strip_gutenberg` on a fake five-line string containing both markers, and a missing-marker case that raises.
- `tokenize` on the "Don't" example above.
- `top_k` **ties**: for `["b", "a", "b", "a", "c"]` with k = 2, the docs tell you the order of equal counts. Assert it. Add a stopwords case.
- `jaccard`: the worked example (`approx`), identical sets, disjoint sets, and your empty-set decision.
- `positions(["x", "y", "x"])`.

### Part B: run it on the books (10 min, script plus Notes)

Write `days/day7_dicts/analyze.py`, with an `if __name__ == "__main__":` guard, that reads the three files (`pathlib.Path(...).read_text(encoding="utf-8")`), strips and tokenizes them, and prints:
- the top 10 tokens of each book, first **without** and then **with** this stopword set (paste it as a constant; it's data, not logic):
```
STOPWORDS = frozenset("""the and to of a i in was her it that he his she you not be
as had with for but is at my him on me have so by all which this from they were
been an there would or what could no very their one will said them mr mrs""".split())
```
- the Jaccard similarity of the three pairs of **vocabularies** (the *set* of distinct tokens of each book).

Notes:
- **B1.** Before running, **predict**: will the top tokens without stopwords tell the books apart? Then explain what you see. One sentence on why the most frequent words in *any* English text are nearly identical.
- **B2.** **Predict** the ranking of the three Jaccard values, then report them with 3 decimals. Did the two Austen books come out most similar?
- **B3. The flaw.** Jaccard on raw vocabularies is biased by **book length**: a longer book has more rare words that the other book doesn't contain, and that inflates the union. Print each book's vocabulary size next to the Jaccard values. Then recompute Jaccard using only words that occur **at least 5 times** in each book (the `Counter` makes that easy). Does the ranking change? Two sentences on which version you'd trust, and why.

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run python days/day7_dicts/analyze.py
```
All pass or run. Paste the output into Notes. Make one commit for Day 7, and check that the data files are **not** in it.

### Stretch

- **S1.** `Counter` supports `+`, `-`, `&` and `|`. Use `&` on two books' Counters and explain what the result means statistically.
- **S2.** Make `jaccard` generic: `jaccard(a: set[T], b: set[T]) -> float`, with a type variable from the 3.12+ syntax (`def jaccard[T](...)`). Show that mypy accepts sets of ints and sets of tuples, and rejects mixing them.
- **S3.** Time `word in vocab_list` vs `word in vocab_set` for a word near the end, with `timeit`. Relate the ratio to the time-complexity table from Day 6.

---

## 4. Project references

- [`dict`](https://docs.python.org/3/library/stdtypes.html#mapping-types-dict): `get`, `setdefault`, `items`; [`set` / `frozenset`](https://docs.python.org/3/library/stdtypes.html#set-types-set-frozenset): `&`, `|`, `len`
- [`collections.Counter`](https://docs.python.org/3/library/collections.html#collections.Counter): construction from an iterable, [`most_common`](https://docs.python.org/3/library/collections.html#collections.Counter.most_common) (tie order); [`collections.defaultdict`](https://docs.python.org/3/library/collections.html#collections.defaultdict)
- [hashable (glossary)](https://docs.python.org/3/glossary.html#term-hashable); [`hash`](https://docs.python.org/3/library/functions.html#hash)
- Strings: [`str.find`](https://docs.python.org/3/library/stdtypes.html#str.find), [`str.index`](https://docs.python.org/3/library/stdtypes.html#str.index), [`str.lower`](https://docs.python.org/3/library/stdtypes.html#str.lower), [`str.isalpha`](https://docs.python.org/3/library/stdtypes.html#str.isalpha), [`str.split`](https://docs.python.org/3/library/stdtypes.html#str.split), [`str.join`](https://docs.python.org/3/library/stdtypes.html#str.join), [`str.startswith`](https://docs.python.org/3/library/stdtypes.html#str.startswith)
- [`enumerate`](https://docs.python.org/3/library/functions.html#enumerate)
- Files (a preview of Day 10): [`pathlib.Path.read_text`](https://docs.python.org/3/library/pathlib.html#pathlib.Path.read_text); always pass `encoding="utf-8"`
- [`.gitignore` patterns](https://git-scm.com/docs/gitignore)
- Typing: [mypy cheat sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html) (`Counter[str]`, `defaultdict[str, list[int]]` annotations); S2: [generic functions (PEP 695 syntax)](https://docs.python.org/3/reference/compound_stmts.html#generic-functions)
- [`timeit`](https://docs.python.org/3/library/timeit.html) (S3)

## 5. Common failure to expect

Counting the Gutenberg license as part of the book. If `strip_gutenberg` silently returns the whole text, for example because a marker wasn't found and you didn't raise, "project", "gutenberg" and "license" turn up in your counts and inflate every Jaccard value, since all three books share that boilerplate. Check: is `"gutenberg"` anywhere in your stripped tokens? It shouldn't be.

## To submit

Say "Submit Day 7". Notes.md (in `days/day7_dicts/`): minutes per part; the marker lines you found; Part 0 predictions vs actuals; the "don't" limitation; the A3 `frozenset` comment; your A4 empty-set decision; B1 to B3 with predictions, numbers and explanations; the four command outputs; what broke; one doubt.
