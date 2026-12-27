# Day 11: First-class functions, lambdas, closures, `sorted(key=)`, `functools`

Expands the syllabus's Day 11 brief: *Levenshtein distance with `lru_cache`, then use it to fuzzy-match messy category labels.* Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** treat functions as **values** you can pass around, store and return, and use that to clean a column of hand-typed category labels. This is the problem behind every "Electonics / ELECTRONICS / electronic" mess in a real dataset.

## What's new today (and what isn't)

- **One new design idea:** passing a function *as an argument*, for example `min(choices, key=...)`, so the caller decides **how** things are compared.
- **New syntax:** `lambda`; the `key=` parameter of `sorted`, `min` and `max`; applying a decorator (`@lru_cache`); and a function defined *inside* another one (a closure).
- **Reused, nothing new:** recursion (you know it from Java), reading lines from a file (Day 10), `casefold` and `split` (Day 9), a test loop over a table of cases (Day 9), comparing a fast version with a naive oracle (Day 6), and `Counter` (Day 7).
- **No module-level state.** Nothing in today's module is a global that changes. Section 2.B3 shows the one place where a cache legitimately lives.

**Honest time estimate:** reading ~30 min, and a nominal 45-min project. At your pace on Days 8–10, plan on **75–90 min**. Code goes in `src/pyds/days/day11_functions/`, tests in `tests/test_fuzzy.py`, and Notes in `days/day11_functions/Notes.md`.

**Day 10 doesn't need to be finished first.** Nothing here imports `convert.py`.

---

## 1. Reading (≈30 min)

1. **Fluent Python 2e, [ch. 7 "Functions as First-Class Objects"](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch07.html)** (20 min). Read *Treating a Function Like an Object*, *Higher-Order Functions* and *Anonymous Functions*. Skim *The Nine Flavors of Callable Objects*. From *Packages for Functional Programming*, read only the paragraphs on `functools.partial` (you'll use it in S2).
2. **Addition: Fluent Python 2e, [ch. 9](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch09.html), sections *Closures* and *Memoization with functools.cache*** (10 min). Ch. 7 doesn't cover closures or `lru_cache`, and the brief needs both. Skip how decorators are *built*: today you only *apply* one, which is a single line.
3. **Reference only:** [Sorting HOWTO, *Key Functions*](https://docs.python.org/3/howto/sorting.html#key-functions).

### 1.1 Java map

| Python | Java | Note |
| --- | --- | --- |
| `sorted(xs, key=len)` | `xs.sort(Comparator.comparing(String::length))` | `key` takes **one** item and returns what to compare by |
| `lambda w: w[-1]` | `w -> w.charAt(w.length() - 1)` | One expression, with no `return` and no statements |
| `key=len` | `String::length` | **Name** the function and don't call it: `key=len()` is an error |
| closure | a lambda capturing an effectively-final local | Python captures the *variable*, not a copy of its value |
| `@lru_cache` | a hand-written `HashMap` memo | It caches results by arguments, which must be hashable |

### 1.2 The one idea, stated plainly

`min(choices, key=f)` calls `f(c)` for each `c` and returns the `c` with the smallest result. When the comparison needs **two** things (the messy label *and* the candidate), you can't pass `levenshtein` directly, because it takes two arguments and `key` passes one. A `lambda` closes that gap. It's a one-argument function that *remembers* the label from the surrounding code: `lambda c: levenshtein(label, c)`. That remembering is a **closure**.

---

## 2. Project

### Setup

Copy [messy_labels.txt](/mnt/project-files/lessons/day11/messy_labels.txt) into `src/pyds/days/day11_functions/data/`. It has 33 lines: 32 labels and one blank line. Make sure `data/` is gitignored at its real path.

### Skeleton (signatures only; the bodies are yours)

```python
# src/pyds/days/day11_functions/fuzzy.py
CATEGORIES: tuple[str, ...] = ("electronics", "books", "clothing",
                               "home and garden", "toys", "groceries", "sports")

def levenshtein_naive(a: str, b: str) -> int: ...
def levenshtein(a: str, b: str) -> int: ...          # contains a cached inner function
def normalize_label(text: str) -> str: ...
def best_match(label: str, choices: Sequence[str] = CATEGORIES,
               max_distance: int = 2) -> tuple[str | None, int]: ...
```
`run_fuzzy.py` sits beside it, uses an `if __name__ == "__main__":` guard, and prints the report (Part C).

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

```
words = ["banana", "Fig", "apple", "cherry"]
sorted(words), sorted(words, key=len), sorted(words, key=str.casefold)
sorted(words, key=lambda w: (len(w), w))
sorted(words, key=len())
min(words, key=lambda w: w[-1])
f = len; f("abc"), f is len
def make_adder(n): return lambda x: x + n
add3 = make_adder(3); add3(10), add3.__closure__[0].cell_contents
fs = [lambda: i for i in range(3)]; [f() for f in fs]
```
Explain each miss in one sentence. The last line catches almost everyone: a closure captures the **variable**, not its value at the time.

### Part A: tests first (10 min)

In `tests/test_fuzzy.py`, the **first line of real code is the import** of your four functions from `pyds.days.day11_functions.fuzzy`. A test that never calls your code tests nothing (your `test_convert` was `pass`, and it passed). Run pytest **before** writing any function. You must see an `ImportError`. If you don't, the test isn't wired to your module.

1. **A table test for `levenshtein`**, looping over `(a, b, expected)` triples with the case in the assertion message:

| a | b | expected | What it checks |
| --- | --- | --- | --- |
| `""` | `""` | 0 | both empty |
| `""` | `"abc"` | 3 | build from nothing |
| `"abc"` | `""` | 3 | delete everything |
| `"book"` | `"books"` | 1 | one insertion |
| `"kitten"` | `"sitting"` | 3 | the textbook example |
| `"flaw"` | `"lawn"` | 2 | delete at the front, insert at the end |
| `"clohting"` | `"clothing"` | 2 | a swap of two letters costs **2** (see Notes) |

2. **The oracle test (Day 6's pattern):** for every pair in the table, `levenshtein(a, b) == levenshtein_naive(a, b)`, and `levenshtein(a, b) == levenshtein(b, a)` (symmetry).
3. **`best_match`**, three cases: `"ELECTRONICS "` gives `("electronics", 0)`, `"bks"` gives `("books", 2)`, and `"grocery"` gives `(None, 3)`. The last one is a *correct* non-match under today's threshold.
4. **Prove it can fail:** when everything is green, temporarily make the substitution cost always 1 (even for equal letters). Note in Notes which test goes red, then undo it.

### Part B: the functions (20 min)

**B1. `levenshtein_naive(a, b)`: the definition, written as recursion.** The edit distance is the minimum number of single-letter **insertions, deletions and substitutions** that turn `a` into `b`. In English:
- If `a` is empty, the answer is `len(b)` (insert everything). If `b` is empty, it's `len(a)`.
- Otherwise, look at the **last** letters. The cost of the substitution is 0 if they're equal and 1 if not. The answer is the smallest of three options:
  - delete `a`'s last letter: distance(`a` without its last letter, `b`) + 1
  - insert `b`'s last letter: distance(`a`, `b` without its last letter) + 1
  - substitute (or keep) the last letters: distance(both without their last letters) + the substitution cost

  `min` takes several arguments directly: `min(x, y, z)`.

Trace `"ab"` versus `"b"` by hand before you run anything (the answer is 1).

**B2. Timing: why the naive version is unusable (Notes).** Time `levenshtein_naive` with [`time.perf_counter`](https://docs.python.org/3/library/time.html#time.perf_counter) on two strings of `n` different letters each (`"abcdefghij"[:n]` against `"klmnopqrst"[:n]`), for `n` = 6, 7, 8 and 9. Each extra letter multiplies the time by roughly the same factor. Work out that factor, **predict** `n = 10`, then run it. My reference machine took 0.0009 s, 0.0056 s, 0.037 s and 0.17 s for 6 to 9. Explain the cause in one sentence: how many times is the same sub-problem solved?

**B3. `levenshtein(a, b)`: the same recursion, cached.** Inside `levenshtein`, define an inner function `d(i: int, j: int) -> int` that means "the distance between the first `i` letters of `a` and the first `j` letters of `b`". Decorate it with `@lru_cache(maxsize=None)` and return `d(len(a), len(b))`. Its rules are B1's rules, with `i` and `j` in place of slicing. Because `d` is defined inside `levenshtein`, it can read `a` and `b` without taking them as arguments: that's the closure. It also means **every call to `levenshtein` gets a fresh, empty cache**, which disappears when the call returns. Then time it on two 20-letter strings.

Notes question: what would change if you put `@lru_cache` on `levenshtein(a, b)` itself, at module level? Is that module-level state? Why would it be harmless here, when Day 10's module-level `USED_RECORD_NUMBERS` was a bug? (Hint: what does a *pure* function promise?)

**B4. `normalize_label(text)`:** case-fold, then collapse runs of whitespace to single spaces and strip the ends. `" ".join(text.split())` does both; work out why. Don't remove punctuation: `"TOYS!!"` should keep its `!!` so the distance measures it.

**B5. `best_match(label, choices, max_distance)`:**
1. Normalize the label.
2. Find the closest choice with `min(choices, key=...)`. The key is a `lambda` that computes the distance from the normalized label to one choice.
3. Return `(choice, distance)` if the distance is at most `max_distance`, otherwise `(None, distance)`. Return the distance either way: the report needs it.

On a tie, `min` returns the **first** of the tied choices in `choices` order. That's a rule you're relying on, so say so in the docstring.

### Part C: the report (10 min, `run_fuzzy.py` and Notes)

1. Read the labels file line by line, skip blank lines, and call `best_match` on each label. Collect `(label, match, distance)` tuples in a list.
2. Print them **sorted by distance, then by label**, using `sorted(..., key=lambda row: ...)` with a tuple key, as in Part 0. Use `repr(label)` so the trailing space in `'ELECTRONICS '` is visible.
3. Print how many labels matched and how many didn't. The reference is **32 labels: 27 matched, 5 unmatched.**
4. **Data reasoning (Notes).** Read your output row by row.
   - Find the **false positives**: labels that got a confident match that's wrong. There are two, both at distance 1. Why are short words the most dangerous?
   - Find the **false negatives**: labels a human would map, but your threshold rejected. There are three.
   - Suggest one change to the matching rule that fixes at least one of each kind, and name a case it would break. A threshold relative to the label's length is one idea; a hand-written list of synonyms is another.

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run python src/pyds/days/day11_functions/run_fuzzy.py
```
All pass or run. Paste the output into Notes. Make one commit for Day 11.

### Stretch

- **S1.** Transpositions: "Clohting" costs 2 under Levenshtein, but a typist made **one** mistake. Read about the [Damerau–Levenshtein](https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance) "optimal string alignment" variant. Add the extra rule to a copy of `d` and see which labels change.
- **S2.** Use [`functools.partial`](https://docs.python.org/3/library/functools.html#functools.partial) to make `strict_match = partial(best_match, max_distance=1)`. Rerun the report. Which errors disappear and which new ones appear?
- **S3.** Call `levenshtein` in a way that lets you print the inner function's `cache_info()` for `("kitten", "sitting")`. How many entries are cached, and how does that compare to `(len(a) + 1) * (len(b) + 1)`?

---

## 3. Project references

- Functions as objects: [Fluent Python ch. 7](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch07.html); [`lambda` expressions](https://docs.python.org/3/reference/expressions.html#lambda); [Tutorial §4.9.6 Lambda Expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions)
- Key functions: [`sorted`](https://docs.python.org/3/library/functions.html#sorted), [`min`](https://docs.python.org/3/library/functions.html#min) (also takes several positional arguments); [Sorting HOWTO](https://docs.python.org/3/howto/sorting.html#key-functions); tuples compare element by element: [comparisons](https://docs.python.org/3/reference/expressions.html#value-comparisons)
- Closures: [Fluent Python ch. 9](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch09.html); [nested function scope](https://docs.python.org/3/reference/executionmodel.html#resolution-of-names)
- [`functools.lru_cache`](https://docs.python.org/3/library/functools.html#functools.lru_cache) (`maxsize=None`, `cache_info`), [`functools.partial`](https://docs.python.org/3/library/functools.html#functools.partial) (S2)
- [Decorator syntax](https://docs.python.org/3/reference/compound_stmts.html#function-definitions) (the `@` line above a `def`)
- [`time.perf_counter`](https://docs.python.org/3/library/time.html#time.perf_counter)
- [`collections.abc.Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence) for the `choices` annotation (Day 6)
- [`str.casefold`](https://docs.python.org/3/library/stdtypes.html#str.casefold), [`str.split`](https://docs.python.org/3/library/stdtypes.html#str.split) with no argument, [`str.join`](https://docs.python.org/3/library/stdtypes.html#str.join), [`repr`](https://docs.python.org/3/library/functions.html#repr)
- Background: [Levenshtein distance](https://en.wikipedia.org/wiki/Levenshtein_distance) (the *Definition* section is B1's rules in math notation)

## 4. Common failure to expect

**Calling the function when you mean to pass it.** `sorted(rows, key=distance())` calls `distance` immediately with no arguments and passes the *result* (or an error) as the key. `key=` wants the function **itself**: a name with no parentheses, or a `lambda`. The same applies to `lru_cache`: `@lru_cache(maxsize=None)` has parentheses because `lru_cache(...)` *returns* the decorator. If you mix this up you'll see `TypeError: 'int' object is not callable` or `missing 1 required positional argument`. Read those messages as "I called something I meant to pass, or passed something I meant to call."

## Reference results (verified on Python 3.14)

The Part A table values above are exact. The report gives **32 labels, 27 matched, 5 unmatched**, with `'Sports & Outdoors'` the farthest at distance 11.

## To submit

Say "Submit Day 11". Notes.md (in `days/day11_functions/`):
- minutes per part;
- Part 0 predictions vs actuals;
- the `ImportError` you saw first;
- which test caught the deliberate break;
- B2's timings, growth factor and prediction for `n = 10`;
- the B3 module-level cache answer;
- the Part C report, false positives, false negatives and your proposed rule;
- the four command outputs;
- what broke;
- one doubt.
