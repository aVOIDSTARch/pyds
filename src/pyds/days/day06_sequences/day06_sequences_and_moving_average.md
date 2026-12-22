# Day 6: Lists, tuples, slicing, unpacking, and what operations cost

Expands the syllabus's Day 6 brief. Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** know what each sequence operation costs, the way you know it for `ArrayList`, and use that to turn an O(n·k) algorithm into an O(n) one. Then find out that the fast version has a numerical weakness the slow one doesn't. That trade-off is the real lesson.

**Honest time estimate:** reading ~35 min, project ~35 min (5 warm-up + 20 code and tests + 10 timing and Notes). Code goes in `src/pyds/rolling.py` and `tests/test_rolling.py`. Notes go in `days/day6_sequences/Notes.md`.

---

## 1. Reading (≈35 min)

1. **Fluent Python 2e, [ch. 2 "An Array of Sequences"](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch02.html)** (22 min). Read *Overview of Built-In Sequences*; *Tuples Are Not Just Immutable Lists*; *Unpacking Sequences and Iterables*; *Slicing*; *Using + and * with Sequences*, including the *A += Assignment Puzzler* (Day 4's S3); and *When a List Is Not the Answer*, for the `deque` part. **Skip** list comprehensions and generator expressions (Day 8), pattern matching, and memory views.
2. **Python for Data Analysis 3e, [§3.1 Data Structures and Sequences](https://wesmckinney.com/book/python-builtin.html#tut_data_structures)** (8 min, free). Read *Tuple*, *List* and *Built-In Sequence Functions*. Dicts and sets are Day 7.
3. **[Time complexity of operations on built-in types](https://docs.python.org/3/builtins/time-complexity.html)** (5 min). This is the official table. Read the `list` section and its notes.

### 1.1 Java map

| Python | Java | Note |
| --- | --- | --- |
| `list` | `ArrayList<Object>` | A dynamic array of references. Same costs: `append` amortized O(1), `insert(0, x)` / `pop(0)` O(n), `x in xs` O(n) |
| `tuple` | `List.of(...)`, or a `record` | Immutable. Used for fixed-shape records and multiple return values, not as "a list you can't change" |
| `collections.deque` | `ArrayDeque` | O(1) at both ends. Use it when you'd call `pop(0)` on a list |
| `xs[i:j]` | `new ArrayList<>(xs.subList(i, j))` | A slice is a **copy**, and copying costs O(j − i). Java's `subList` is a view; Python's slice is not |
| `a, b = b, a` | a temp variable | Tuple packing and unpacking |
| `first, *rest = xs` | none | Extended unpacking |
| `xs[-1]` | `xs.get(xs.size() - 1)` | Negative indices count from the end |

### 1.2 The cost model that matters today

A slice copies. So `sum(prices[i:i + k])` costs O(k): k element copies, then k additions. Do it for every one of the n − k + 1 windows, and the naive moving average costs **O(n·k)**. With k = 200 (a common trading-day window) on a million rows, that's 200 million operations to produce a million numbers.

The O(n) idea: consecutive windows share k − 1 elements. Moving the window one step adds **one** value at the front and drops **one** value at the back. So keep a running sum and update it in O(1) per step. Every rolling-window function in pandas (`.rolling(k).mean()`) is built on this idea.

---

## 2. Project (≈35 min)

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

Prediction first, then the actual result, and one sentence per miss.

```
a = [1, 2, 3]
a[5:10]
a[-2:]
a[::-1]
first, *rest = [1, 2, 3]; rest
type((1)), type((1,))
b = [1, 2, 3, 4]; b[1:3] = [9]; b
c = a[:]; (c is a, c[0] is a[0])
```

### Part A: simple moving average (from the brief, 20 min)

**A1.** In `src/pyds/rolling.py`, write `sma(prices: Sequence[float], k: int) -> list[float]` in **O(n)**, using the running-sum idea from §1.2.
- Import `Sequence` from `collections.abc`. It means "any indexable, sliceable sequence", so callers can pass a list *or* a tuple. That's today's topic applied to your own signature.
- The output has one value per **complete** window: n − k + 1 values. The first is the mean of `prices[0:k]`.
- Hint, not code: the value leaving the window is always exactly k positions behind the value entering it. Slicing and `zip` can express that pairing without index arithmetic.
- **You decide, and document in the docstring:** `k <= 0` (should be an error), and `k > len(prices)` (an empty list, or an error?). Justify your choice in one docstring line.
- Don't mutate `prices`.

**A2.** In `tests/test_rolling.py`, write `sma_naive` as the **reference implementation**: a direct, obviously correct O(n·k) version, one slice-and-sum per window. It lives in the test file, not the package. A test oracle should be simple enough to trust by reading it, and you don't want to ship the slow version.

**A3. The equivalence test** (this is the brief's "test proving it matches"). Generate 500 prices with a seeded `random.Random(…)` so the test is reproducible. Then, for several k including **1**, a small k, a large k, and **k = len(prices)**, assert `sma(xs, k) == pytest.approx(sma_naive(xs, k))`. In Notes, explain in one sentence why `approx` is needed here, when the naive version is "the right answer" and both use the same numbers. Day 4 has the answer.

**A4. Edge tests:** a tuple input works; your `k > len` decision; `k <= 0` raises; the input is unchanged after the call.

### Part B: the cost and the catch (10 min, Notes)

**B1. Measure it.** In a REPL or a small script in your day folder (not in the tests), time both versions with `timeit` on 100,000 seeded random prices, for k = 10, 100 and 1000. Use `min(timeit.repeat(..., number=1, repeat=3))`. Put a table in Notes. **Predict first:** as k grows 10× each time, what should happen to each column? Then explain the actual numbers. Where does the naive version's time go, and why is the fast version's time flat?

**B2. The catch: a bad tick.** Real price feeds contain glitches. Run both versions on

```
d = [100.37] * 5 + [1e9] + [100.37] * 20     # one bad tick of 1e9
```

with k = 3, and compare the **last** value of each. The spike left the window long ago, so both should say exactly 100.37. One of them doesn't. Predict which one and roughly how big the error will be (use `math.ulp(1e9)`), then check. In two or three sentences, explain why the running sum *remembers* the spike forever while the naive version recovers, and name one way to fix it that stays O(n) overall.

**B3. Design comparison (one sentence).** pandas' `Series.rolling(k).mean()` returns n values, with NaN for the first k − 1. Yours returns n − k + 1. Name one advantage of each convention.

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
```
All pass. Paste the output into Notes. Make one commit for Day 6.

### Stretch

- **S1.** Implement the other O(n) approach: prefix sums (cumulative totals) with `itertools.accumulate`, where window sum = `c[i + k] − c[i]`. Run B2 on it too. Is it better or worse than the running sum on the bad tick, and why? (Hint: what's the magnitude of the numbers being subtracted?)
- **S2.** Make your running-sum `sma` survive B2 without giving up O(n), for example by recomputing the window sum from scratch every k steps. Add B2 as a regression test that pins the fixed behaviour.
- **S3.** Rewrite `sma` using a `collections.deque(maxlen=k)` as the window. Is it cleaner? Is it faster? Measure instead of guessing.

---

## 3. Project references

- Sequences: [common sequence operations](https://docs.python.org/3/library/stdtypes.html#common-sequence-operations) (indexing, slicing, `len`, `in`); [lists](https://docs.python.org/3/library/stdtypes.html#lists); [tuples](https://docs.python.org/3/library/stdtypes.html#tuples)
- [`collections.abc.Sequence`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Sequence) (for the type hint)
- Unpacking: [tuples and sequences (Tutorial §5.3)](https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences); [`zip`](https://docs.python.org/3/library/functions.html#zip), and note what its `strict=` does when the lengths differ *on purpose*; [`enumerate`](https://docs.python.org/3/library/functions.html#enumerate)
- [Time complexity table](https://docs.python.org/3/builtins/time-complexity.html)
- [`random.Random`](https://docs.python.org/3/library/random.html#random.Random) (seeded generator), [`random.uniform`](https://docs.python.org/3/library/random.html#random.uniform)
- [`timeit`](https://docs.python.org/3/library/timeit.html): `timeit.repeat`, and the note on why to take the **minimum**
- [`math.ulp`](https://docs.python.org/3/library/math.html#math.ulp)
- pytest: [`pytest.approx`](https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx), [`pytest.raises`](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)
- S1: [`itertools.accumulate`](https://docs.python.org/3/library/itertools.html#itertools.accumulate). S3: [`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque)
- pandas (B3, reading only): [`Series.rolling`](https://pandas.pydata.org/docs/reference/api/pandas.Series.rolling.html)

## 4. Common failure to expect

An off-by-one in the window count. Your output must have exactly n − k + 1 values. Check that with an assert on `len(...)` for k = 1 (n values) and k = n (one value) before you compare any numbers. An equivalence test against `sma_naive` only helps if `sma_naive` itself is right, so read it once more against the definition: window *i* covers `prices[i]` through `prices[i + k - 1]`.

## To submit

Say "Submit Day 6". Notes.md (in `days/day6_sequences/`): minutes per part; Part 0 predictions vs actuals; the A3 `approx` sentence; the B1 table with prediction and explanation; B2 prediction, numbers and explanation; B3; the three command outputs; what broke; one doubt.
