# Day 4: Names, objects, mutability, and number semantics

Expands the syllabus's Day 4 brief. Nothing here replaces it; anything beyond the brief is marked **Addition**. One part of the brief is **corrected** (see the box in §1.3), because its premise is false on the Python you installed.

**Prerequisite:** Day 3's repo passes `ruff check`, `mypy src` and `pytest`. If it doesn't, finish Day 3 first. Day 4 lives inside that repo.

**Goal:** stop thinking of Python variables as boxes. After today you can predict, before running anything, when two names share one object, when a change leaks through a function call or a copy, and which of three different float errors you are looking at.

**Honest time estimate:** reading ~35 min, project ~35 min (5 warm-up + 15 aliasing + 15 floats). If you blow past 50 minutes on the project, stop, write down where the time went, and submit what you have. A diagnosed overrun is worth more than a silent one.

---

## 1. Reading (≈35 min)

Read in this order.

1. **Ned Batchelder, [Facts and myths about Python names and values](https://nedbatchelder.com/text/names.html)** (12 min). The single best explanation of Python's model. Read all of it.
2. **Fluent Python 2e, [ch. 6 "Object References, Mutability, and Recycling"](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch06.html)** (15 min; the online chapter needs an O'Reilly login, so use your copy of the book if you don't have one). Read these sections: *Variables Are Not Boxes*; *Identity, Equality, and Aliases* (including *Choosing Between == and is* and *The Relative Immutability of Tuples*); *Copies Are Shallow by Default*; *Function Parameters as References*, **stopping at** *Mutable Types as Parameter Defaults*, which is Day 5. Skip `del`, garbage collection and the "tricks Python plays" section.
3. **Python Tutorial §3.1.1 [Numbers](https://docs.python.org/3/tutorial/introduction.html#numbers)** (3 min, skim): `/` vs `//` vs `%`.
4. **Python Tutorial §15 [Floating-Point Arithmetic: Issues and Limitations](https://docs.python.org/3/tutorial/floatingpoint.html)** (10 min). Read all of it, including §15.1 Representation Error. This page is the answer key to half of today's project, which is fine: the project asks you to *predict and pin* the numbers, not discover them.

### 1.1 Java map

| Python | Java | The trap for a Java programmer |
| --- | --- | --- |
| Every name is a reference, including to ints and floats | Objects are references; `int`/`double` are primitives | There are no primitives. `x = 5` binds a name to an int object. |
| `a is b` | `a == b` on references | Python's `==` is Java's `.equals()`, not Java's `==` |
| `a == b` (calls `__eq__`) | `a.equals(b)` | |
| `x is None` | `x == null` | This is the one routine use of `is` |
| Argument passing: "call by sharing" | Same as Java for objects | Mutating a parameter's object is visible to the caller; rebinding the parameter is not |
| `int` is arbitrary precision | `long` overflows silently; `BigInteger` | `2**64` just works |
| `-7 // 2 == -4` (floors) | `-7 / 2 == -3` (truncates) | Sign rules for `//` and `%` differ |
| `float` is an IEEE 754 double | `double` | Same bits, same errors |
| `decimal.Decimal` | `BigDecimal` | `Decimal(0.1)` has Java's `new BigDecimal(0.1)` bug |
| `copy.copy` / `copy.deepcopy` | `clone()` (shallow) / hand-written | `list(a)`, `a[:]`, `a.copy()`, `dict(d)` are all shallow |

### 1.2 The object model in six rules

1. **Assignment binds a name; it never copies.** After `b = a`, both names refer to one object. If that object is mutable, a change through either name is visible through both.
2. **Mutating and rebinding are different operations, and `+=` does whichever the type supports.** On a list, `a += [4]` mutates in place (same `id`); `a = a + [4]` builds a new list and rebinds `a`. On a tuple, `+=` can only rebind. That is why `t = (1, 2); u = t; t += (3,)` leaves `u == (1, 2)`, while the same lines with lists change both names.
3. **Functions receive references.** Inside `def f(xs)`, `xs.append(99)` changes the caller's list; `xs = [0]` only rebinds the local name. Same as Java.
4. **Copies are shallow by default.** Copying a container copies the outer container only: the new list or dict holds references to the *same* inner objects. `[[0] * 3] * 3` is worse: it isn't even a copy, it is three references to one inner list.
5. **`is` tests identity; use it for `None` and almost nothing else.** Whether two equal small ints or strings are the same object is a CPython caching detail that changes between versions and contexts. Never build logic on it.
6. **Containers check identity before equality.** `nan == nan` is `False` (IEEE 754 says so), but `nan in [nan]` is `True`, because `in` tries `is` first. This matters the day you deduplicate data that contains NaN.

### 1.3 Numbers: three different float errors, three different tools

Floats are binary fractions, so `0.1` is stored as `0.1000000000000000055511151231257827021181583404541015625`. Keep three kinds of error apart. Mixing them up is the most common confused explanation in numerical code reviews.

| Error | What goes wrong | Tool |
| --- | --- | --- |
| **Representation** | The decimal number you wrote doesn't exist as a float | `decimal.Decimal` (built from a **string**) or `fractions.Fraction` |
| **Accumulation** | Each `+` rounds; rounding errors pile up across a long sum | `math.fsum` (one rounding at the end); since 3.12 the built-in `sum()` also compensates |
| **Comparison** | Two computations of "the same" value differ in the last bits | `math.isclose`, `pytest.approx`; never `==` on computed floats |

`math.fsum` fixes accumulation and **cannot** fix representation: it returns the correctly rounded sum *of the floats you gave it*, and those are already not the decimals you meant. `math.ulp(x)` tells you the gap between `x` and the next float. Near `1e16` that gap is `2.0`, so adding `0.1` to `1e16` changes nothing.

Integers: Python ints never overflow, but **floats represent integers exactly only up to 2**53**. Above that, `float(n)` silently rounds. In data work this bites when integer IDs pass through a float column, which pandas does whenever a column has a missing value (Month 3).

> **Correction to the syllabus brief.** The brief says "show why `sum([0.1]*10) != 1.0`". On Python 3.12 and later that expression is `True`, not a mismatch: `sum()` now uses compensated (Neumaier) summation for floats ([`sum` docs, "Changed in version 3.12"](https://docs.python.org/3/library/functions.html#sum)). The tutorial page you just read shows it. The accumulation error is still real: an explicit `total += x` loop, which is what every Java loop and every Python before 3.12 does, gives `0.9999999999999999`. So today's project demonstrates the error with that loop and pins `sum()`'s newer behaviour with a test. Lesson for you: **a claim about floats is a claim about a specific interpreter. Test it; don't quote it.** (The syllabus row has been corrected to match.)

---

## 2. Setup

Create `days/day4_objects/`. Today's code is two test files in that folder, each holding the functions it tests. For a demonstration day that's fine, and it avoids import plumbing. Name them **`test_day4_aliasing.py`** and **`test_day4_floats.py`**. The `day4` in the names is not decoration: without `__init__.py` files, pytest imports test files as top-level modules, so two days that both have `test_floats.py` would collide ([pytest: choosing an import mode](https://docs.pytest.org/en/stable/explanation/goodpractices.html#choosing-an-import-mode)).

Check that a bare `uv run pytest` at the repo root actually collects these files. Look at the test count. If your Day 3 config set `testpaths`, it won't. Fix the config, not the command.

---

## 3. Project (≈35 min)

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

In Notes.md, **write your prediction for each line before running anything**, then run them in `uv run python` and record the actual result next to it. Wrong predictions cost nothing; changed predictions cost a lot. Grading looks only at whether you can explain each miss.

```
-7 // 2
-7 % 2
int(-3.7)
round(2.5), round(3.5)
2**64
float(2**53 + 1) == 2**53
0.1 + 0.2 == 0.3
nan = float("nan"); (nan == nan, nan in [nan])
a = [1, 2]; b = a; a += [3]; b
t = (1, 2); u = t; t += (3,); u
```

For each miss, write one sentence of explanation, citing the rule from §1.2 or §1.3.

### Part A: three aliasing bugs (`test_day4_aliasing.py`, from the brief, 15 min)

For **each** bug write a `*_buggy` function and a fixed function with the same signature, and **two tests**: one that *pins the bug* (asserts the surprising behaviour actually happens, with an `is` check as the evidence) and one that proves the fix (asserts the correct result *and* that the caller's data is untouched where relevant). A bug you can't reproduce in a test is an anecdote.

**A1. Confusion-matrix rows that are one row.**
`confusion_matrix(y_true: list[int], y_pred: list[int], n_classes: int) -> list[list[int]]`. Row = true class, column = predicted class. The buggy version initializes with `[[0] * n_classes] * n_classes`. Use `y_true=[0, 1, 1]`, `y_pred=[0, 1, 0]`, `n_classes=2`, and work out the correct matrix **by hand first**.

**A2. A "pure" transform that corrupts the raw data.**
`clip(xs: list[float], lo: float, hi: float) -> list[float]`, which limits every value to `[lo, hi]` (you'll clip outliers in feature engineering constantly). The buggy version overwrites `xs[i]` in place *and* returns `xs`, so the caller thinks they got a new list. Your bug test must show that the caller's `raw` list changed and that the returned list `is` the caller's list. Fix: return a new list. Then answer in Notes: `list.sort()` returns `None` and `sorted()` returns a new list. What convention is the buggy `clip` breaking, and why is "mutate **and** return" the worst of both?

**A3. An experiment variant that rewrites the baseline.**
Feature groups for an ablation study: `base = {"numeric": ["age", "income"], "categorical": ["city"]}`. Write `add_feature(groups: dict[str, list[str]], group: str, feature: str) -> dict[str, list[str]]`, which returns a *new* configuration with one feature added. The buggy version starts from `groups.copy()`. Your bug test must show that the variant is a different dict (`is not`) and still shares the inner list (`is`), and that `base` has silently grown. Fix it, and in Notes name **one** fix other than the one you used, with its trade-off.

For each of A1 to A3, add one sentence to Notes: *which single object is shared, and which names or slots refer to it.*

### Part B: floats (`test_day4_floats.py`, brief as corrected above, 15 min)

Write `naive_sum(xs: list[float]) -> float` as an explicit `total += x` loop. Then pin each of the following with tests. **Every expected value in an assert must be an exact literal you predicted and then confirmed.** No `approx` in Part B: the point is to pin exact float behaviour.

**B1. Accumulation.** For `[0.1] * 10`: `naive_sum`, `sum`, and `math.fsum` results.

**B2. Cancellation.** For `CANCEL = [1e16, 0.1, 0.2, 0.3, -1e16]`: the results of all three. They are **three different numbers**. In Notes, explain each one in a sentence that predicts the number itself (rule from Math Day 1: a "because" must predict the specific value). `math.ulp` is your evidence for the first one.

**B3. Representation.** Show that `math.fsum([0.1, 0.2])` is still not `0.3`, and that `Decimal` built from **strings** gets `0.3` exactly. Then pin the trap: `Decimal(0.1) != Decimal("0.1")`. Ruff may flag that line, and in production code it would be right. Here the bug is the point, so suppress **that one rule on that one line** with `# noqa: <CODE>` and a short reason. Never disable a rule globally to get one line through.

**B4. Design decision (Addition, Notes plus maybe one line of code).** Should `pyds.stats.mean` use `sum` or `math.fsum`? Run both on `[0.1] * 10` and on `CANCEL`, and decide in **one sentence that cites the numbers**. If you switch, add a test to `tests/test_stats.py` that pins the case that justified the switch, and check whether your Day 3 `pytest.approx` test still needs `approx` (predict first).

### Done means

From the repo root, all pass, and you paste the output into Notes.md:
```
uv run ruff check
uv run mypy src days/day4_objects
uv run pytest
```
mypy is strict, so test functions need `-> None`. Then make **one commit** for Day 4 with a message that says what it contains.

### Stretch

- **S1.** A hypothesis property test asserting `sum(xs) == math.fsum(xs)` for lists of finite floats. It will fail. Paste the shrunk counterexample, and explain in two sentences why compensated summation is better than naive but still not correctly rounded.
- **S2.** `dict.fromkeys(["cat", "dog"], [])` used to group image filenames by label is a fourth aliasing bug. Pin it and fix it.
- **S3.** In a REPL, `t = ([1, 2],)`, then `t[0] += [3]`. Predict, run, then print `t`. Explain why it raises **and** succeeds (Fluent Python covers this in ch. 2; rule 2 above is enough to work it out).

---

## 4. Project references

- Identity and equality: [comparisons, `is` / `is not`](https://docs.python.org/3/reference/expressions.html#is-not); [objects, values and types](https://docs.python.org/3/reference/datamodel.html#objects-values-and-types)
- Python FAQ, [Programming FAQ](https://docs.python.org/3/faq/programming.html): read the entries *Why did changing list 'y' also change list 'x'?*, *How do I write a function with output parameters (call by reference)?*, *How do I copy an object in Python?*, *How do I create a multidimensional list?*, *Why does -22 // 10 return -3?*
- [`copy` module](https://docs.python.org/3/library/copy.html): `copy.copy`, `copy.deepcopy`
- Lists and dicts: [mutable sequence operations](https://docs.python.org/3/library/stdtypes.html#mutable-sequence-types) (`append`, `+=`, `copy`, `sort`); [`sorted`](https://docs.python.org/3/library/functions.html#sorted); [`dict.copy`](https://docs.python.org/3/library/stdtypes.html#dict.copy); [`dict.fromkeys`](https://docs.python.org/3/library/stdtypes.html#dict.fromkeys) (S2)
- Looping: [`range`](https://docs.python.org/3/library/stdtypes.html#range), [`enumerate`](https://docs.python.org/3/library/functions.html#enumerate), [`zip`](https://docs.python.org/3/library/functions.html#zip) (Day 5 covers these properly; today you only need them to loop), [`min`](https://docs.python.org/3/library/functions.html#min) / [`max`](https://docs.python.org/3/library/functions.html#max)
- Numbers: [numeric types and `//`, `%`, `round`](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex); [`round`](https://docs.python.org/3/library/functions.html#round); [`sum`](https://docs.python.org/3/library/functions.html#sum)
- [`math.fsum`](https://docs.python.org/3/library/math.html#math.fsum), [`math.ulp`](https://docs.python.org/3/library/math.html#math.ulp), [`math.isclose`](https://docs.python.org/3/library/math.html#math.isclose)
- [`decimal`](https://docs.python.org/3/library/decimal.html): the "Quick-start tutorial" section, especially constructing from strings vs floats
- Floats in depth: [Tutorial §15](https://docs.python.org/3/tutorial/floatingpoint.html)
- Type hints for `list[int]`, `dict[str, list[str]]`: [mypy cheat sheet](https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html)
- Ruff: [error suppression, line-level `noqa`](https://docs.astral.sh/ruff/linter/#error-suppression)
- pytest: [import modes and unique test file names](https://docs.pytest.org/en/stable/explanation/goodpractices.html#choosing-an-import-mode); [test discovery and `testpaths`](https://docs.pytest.org/en/stable/explanation/goodpractices.html#conventions-for-python-test-discovery)
- hypothesis (S1): [quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html); `st.lists(st.floats(allow_nan=False, allow_infinity=False))`

## 5. Common failure to expect

Writing the "bug" test so that it passes for the wrong reason. Example: A2's bug test asserts `raw == [0.0, 0.5, 1.0]` but never checks `clipped is raw`, so it would also pass if `clip` returned a fresh list and something else mutated `raw`. Every bug test needs the **identity** assertion that names the mechanism, not only the symptom. The mirror image in Part B is an expected value you copied from the output without predicting it first. That proves the code runs; it doesn't prove you understand it.

## To submit

Say "Submit Day 4". Notes.md: minutes per part; Part 0 predictions vs actuals with an explanation for each miss; the three "which object is shared" sentences; the A2 and A3 questions; the B2 explanations; the B4 decision; the three command outputs; what broke; one doubt.
