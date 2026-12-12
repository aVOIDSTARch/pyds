# Day 5: Control flow and functions; `pyds.stats` from scratch

Expands the syllabus's Day 5 brief. Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Prerequisite:** your repo imports again. If `uv run pytest` still says `No module named 'pyds'`, do the iCloud move from the thread first (repo out of `~/Documents`, `rm -rf .venv`, `uv sync`).

**Goal:** write Python functions the way a Python reviewer expects: iteration without indices, signatures that are hard to call wrong, and no shared mutable defaults. You'll use them to build the first real module of your package: `mean`, `median`, `variance`, `stdev`, tested against the standard library.

**Honest time estimate:** reading ~35 min, project ~35 min (5 warm-up + 25 stats + 5 Notes). Today's code goes into `src/pyds/stats.py` and `tests/test_stats.py`. Notes go in `days/day5_stats/Notes.md`.

---

## 1. Reading (≈35 min)

1. **Python Tutorial §4, [More Control Flow Tools](https://docs.python.org/3/tutorial/controlflow.html)** (20 min). Skim 4.1 to 4.6. **Read 4.8 and all of 4.9 carefully**, especially [4.9.1 Default Argument Values](https://docs.python.org/3/tutorial/controlflow.html#default-argument-values) (including the "Important warning"), [4.9.3 Special parameters](https://docs.python.org/3/tutorial/controlflow.html#special-parameters) (the `/` and `*` markers) and [4.9.4 Arbitrary Argument Lists](https://docs.python.org/3/tutorial/controlflow.html#arbitrary-argument-lists). Skip 4.7 `match`.
2. **Python for Data Analysis 3e, ch. 2, [§2.3 Python Language Basics](https://wesmckinney.com/book/python-basics.html#tut_basics)** (12 min, free online). Read *Language Semantics* (a good recap of Day 4) and *Control Flow*. Skim *Scalar Types*.
3. **[Truth Value Testing](https://docs.python.org/3/library/stdtypes.html#truth-value-testing)** (3 min). It's short, and it's the whole rule.

### 1.1 Java map

| Python | Java | The trap for a Java programmer |
| --- | --- | --- |
| `for x in xs:` | `for (double x : xs)` | Writing `for i in range(len(xs))` and then `xs[i]` is the Java habit a reviewer flags first |
| `for i, x in enumerate(xs):` | index loop | Use it when you need the index *and* the value |
| `for a, b in zip(xs, ys, strict=True):` | two indices in lockstep | Without `strict=True`, `zip` silently stops at the shorter input |
| Truthiness: `if xs:` | `if (!xs.isEmpty())` | `0`, `0.0`, `""`, `[]`, `{}` and `None` are all falsy, so `if not x:` can't tell 0 from "missing" |
| Default argument `def f(x, k=1)` | Overloading | The default is evaluated **once**, at `def` time, and shared by every call |
| Keyword-only `def f(x, *, ddof=1)` | Builder pattern, named constants | Callers must write `ddof=0`; `f(xs, 0)` is a `TypeError` |
| `*args` | varargs `double... xs` | `args` is a tuple |
| `**kwargs` | `Map<String, Object>` | Use it sparingly: it hides the signature from the reader and from mypy |

### 1.2 Four rules for today

1. **Iterate over things, not over indices.** Index loops are only for when the index is the point.
2. **A mutable default is created once and shared.** `def add_tag(tag, tags=[])` gives every call that omits `tags` the *same* list. This is Day 4's aliasing at function-definition time. The fix is `tags: list[str] | None = None`, then `if tags is None: tags = []` inside the function.
3. **Test `None` with `is None`, not with truthiness.** `if not threshold:` treats a legitimate `0.0` as "not given". In data code, zero is real data.
4. **Make flags keyword-only.** In `variance(xs, 0)`, a reader can't tell what `0` means. In `variance(xs, ddof=0)`, they can. The `*` in the signature enforces it.

### 1.3 The statistics you're implementing

For data x₁ … xₙ with mean x̄:
- **median:** the middle value of the *sorted* data. For even n, the average of the two middle values.
- **variance:** the average squared deviation, Σ(xᵢ − x̄)² / (n − ddof).
  - **ddof = 0** (divide by n): the **population** variance. Use it when your data *is* the whole population.
  - **ddof = 1** (divide by n − 1, Bessel's correction): the **sample** variance. It's an unbiased estimate of the population variance from a sample. That is almost always your situation in data science, and it's what the CSCI E-106 regression course will assume.
- **stdev:** the square root of the variance, in the same units as the data.

**Why this matters beyond homework:** libraries disagree on the default. `statistics.variance` and pandas `Series.var()` default to the sample variance (ddof=1). NumPy's `np.var` defaults to ddof=0. The same column gives different numbers depending on the library, and nothing warns you. Your API will make the caller choose consciously.

---

## 2. Project (≈35 min)

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

As on Day 4: write the prediction **first**, then run and record the actual result. Explain each miss in one sentence.

```
def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags
add_tag("a"), add_tag("b")

[bool(v) for v in (0, 0.0, "", [], None, "0", [0], float("nan"))]
list(enumerate("ab", start=1))
list(zip([1, 2, 3], "ab"))
list(zip([1, 2, 3], "ab", strict=True))
def scale(x, *, by=1.0): return x * by
scale(2, 3)
```

### Part A: `pyds.stats` (from the brief, 25 min)

In `src/pyds/stats.py`, everything fully typed and passing strict mypy:

1. **`mean(xs: list[float]) -> float`**. Keep your Day 3 empty-list decision and your Day 4 B4 `sum` vs `fsum` decision. If Day 3 left `mean([])` raising `ZeroDivisionError` by accident, make it a deliberate `ValueError` with a message.
2. **`median(xs: list[float]) -> float`**. Odd and even lengths. It must **not** reorder the caller's list. That's Day 4's A2 lesson, so choose between `sorted()` and `.sort()` accordingly. Empty input raises `ValueError`.
3. **`variance(xs: list[float], *, ddof: int = 1) -> float`**. `ddof` is keyword-only. Use the **two-pass** definition from §1.3: compute the mean first, then sum the squared deviations. Raise `ValueError` if `len(xs) - ddof <= 0`, because that would mean dividing by zero or a negative number.
4. **`stdev(xs: list[float], *, ddof: int = 1) -> float`**, built on `variance`. Don't duplicate its logic.

In `tests/test_stats.py`:

5. **Test against the standard library.** Define at least four datasets: an even length, an odd length, one with negative values, and `[1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]`. For **each** dataset, check all six pairings: `mean` with `statistics.mean`, `median` with `statistics.median`, `variance` with `statistics.variance`, `variance(..., ddof=0)` with `statistics.pvariance`, `stdev` with `statistics.stdev`, and `stdev(..., ddof=0)` with `statistics.pstdev`. Use `pytest.approx`. A `for` loop over the datasets inside one test is fine today; Day 15 teaches `parametrize`.
6. **A test that `median` leaves its input unchanged.**
7. **Error tests:** empty input for `mean` and `median`, a single value for `variance` with the default ddof, and a check that a single value **is** fine with `ddof=0` (what should it return?).
8. **Day 3 debt:** your current `test_mean` asserts both `== 2` and `== 3`, so it can never pass. Delete the wrong assertion.

### Part B: data reasoning (Notes, 5 min)

**B1. Why two-pass?** A common "shortcut" formula is variance = mean of the squares − square of the mean. For the 1e9 dataset, compute that formula in a REPL, using population (ddof=0) to keep it simple, and compare it with your `variance(xs, ddof=0)` and `statistics.pvariance`. **Predict before you run:** the true answer is small (the values differ by only 4 to 16). What will the shortcut give, and why? Your explanation must reference Day 4 (how many integers a float can represent exactly, and what happens when you square 1e9).

**B2. Which ddof?** In one sentence each: you compute the variance of (a) the response times of **all** 412 requests your server handled yesterday, and (b) 50 survey responses from a city of 2 million. Which ddof for each, and why?

**B3. Signature design.** Why is `ddof` keyword-only, and what concrete bug does that prevent? Name the library pair from §1.3 whose defaults differ.

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
```
All pass. Note that mypy now covers `tests/` too, so test functions need `-> None`. Paste the output into Notes. Make one commit for Day 5.

### Stretch

- **S1.** Add a hypothesis property test: for any list of at least two finite floats, `variance(xs) >= 0`, and shifting every value by a constant leaves the variance (approximately) unchanged. Choose your float bounds carefully, and write down what hypothesis found the first time.
- **S2.** What do `statistics.median` and your `median` return for `[1.0, float("nan"), 3.0]`? Read the "NaN" note in the `statistics` docs, then decide whether your function should raise on NaN. Write the decision in the docstring.
- **S3 (*args design, Notes only).** `statistics.mean` takes one iterable, not `*args`. Explain why `mean(*xs)` would be a worse API for a million-row column. Python's own `max` accepts both forms; what does that cost?

---

## 3. Project references

- Control flow: [`for`](https://docs.python.org/3/tutorial/controlflow.html#for-statements), [`range`](https://docs.python.org/3/library/stdtypes.html#range), [`enumerate`](https://docs.python.org/3/library/functions.html#enumerate), [`zip` (and `strict=`)](https://docs.python.org/3/library/functions.html#zip)
- Functions: [default argument values](https://docs.python.org/3/tutorial/controlflow.html#default-argument-values), [keyword-only arguments](https://docs.python.org/3/tutorial/controlflow.html#keyword-only-arguments), [arbitrary argument lists](https://docs.python.org/3/tutorial/controlflow.html#arbitrary-argument-lists), [unpacking argument lists](https://docs.python.org/3/tutorial/controlflow.html#unpacking-argument-lists)
- [Truth value testing](https://docs.python.org/3/library/stdtypes.html#truth-value-testing); [`is None`](https://docs.python.org/3/reference/expressions.html#is-not)
- Sorting: [`sorted`](https://docs.python.org/3/library/functions.html#sorted) vs [`list.sort`](https://docs.python.org/3/library/stdtypes.html#list.sort); [Sorting HOWTO](https://docs.python.org/3/howto/sorting.html)
- Indexing and arithmetic: [`//` and `%`](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex) (middle index, odd/even); [sequence indexing](https://docs.python.org/3/library/stdtypes.html#common-sequence-operations)
- [`math.sqrt`](https://docs.python.org/3/library/math.html#math.sqrt), [`math.fsum`](https://docs.python.org/3/library/math.html#math.fsum)
- [`statistics`](https://docs.python.org/3/library/statistics.html): [`mean`](https://docs.python.org/3/library/statistics.html#statistics.mean), [`median`](https://docs.python.org/3/library/statistics.html#statistics.median), [`variance`](https://docs.python.org/3/library/statistics.html#statistics.variance), [`pvariance`](https://docs.python.org/3/library/statistics.html#statistics.pvariance), [`stdev`](https://docs.python.org/3/library/statistics.html#statistics.stdev), [`pstdev`](https://docs.python.org/3/library/statistics.html#statistics.pstdev); note that [`StatisticsError`](https://docs.python.org/3/library/statistics.html#statistics.StatisticsError) is a subclass of `ValueError`
- Exceptions: [raising exceptions](https://docs.python.org/3/tutorial/errors.html#raising-exceptions); pytest: [`pytest.raises`](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions), [`pytest.approx`](https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx)
- Types: [mypy cheat sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html) (`X | None` for the mutable-default fix in Part 0)
- hypothesis (S1): [quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)

## 4. Common failure to expect

Making the tests pass by comparing against the *wrong* reference: checking your default `variance` against `statistics.pvariance`, or the reverse. Both are "variance" and they differ by a factor of n / (n − 1), which is only 1.33 for n = 4 and 1.02 for n = 50, so a sloppy tolerance or a small dataset can hide it. Write down which ddof each `statistics` function uses before you write the assertions, and include at least one small dataset, where the gap is large.

## To submit

Say "Submit Day 5". Notes.md (in `days/day5_stats/`): minutes per part; Part 0 predictions vs actuals with explanations of the misses; B1 (prediction, actual numbers, explanation); B2; B3; the three command outputs; what broke; one doubt.
