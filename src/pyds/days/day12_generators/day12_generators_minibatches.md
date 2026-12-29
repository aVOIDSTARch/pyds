# Day 12: The iterator protocol, generators, `yield from`, `itertools`

Expands the syllabus's Day 12 brief: *generators for sliding windows and shuffled mini-batches, the core of every ML training loop.* Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** write the three small functions that feed data to a model. A sliding window feeds a time-series model. Shuffled mini-batches over several epochs feed one with gradient descent. Then you'll see, with numbers, what goes wrong when you forget to shuffle.

## What's new today (and what isn't)

- **One new design idea:** a **generator function**. A `def` containing `yield` doesn't run when you call it. It returns a generator that runs **up to the next `yield`** each time someone asks for a value, then pauses there with all its local variables intact.
- **New syntax:** `yield`; `yield from`; and the return type `Iterator[...]`. From `itertools`, just `islice`, `count`, `pairwise` and `batched`, and those four only in tests.
- **Reused, nothing new:** generator expressions and exhaustion (Day 8); `random.Random(seed)` (Day 8); slicing and tuples (Day 6); `Sequence`/`Iterable` annotations (Day 6); `statistics.fmean` or your Day 5 `mean`; table tests (Day 9); an oracle to compare against (Days 6 and 11); `pytest.raises` (Day 5).
- **Independent of Days 10 and 11.** Nothing here imports their code.

**Honest time estimate:** reading ~30 min, and a nominal 45-min project. At your recent pace, plan on **75–90 min**. Code goes in `src/pyds/days/day12_generators/batching.py` and `run_training.py`, tests in `tests/test_batching.py`, Notes in `days/day12_generators/Notes.md`.

## Process change: run it before you ask

On Day 11, several bugs reached review that the first run would have shown: a syntax error, and categories in a different case from the normalized label. And the moment a real test existed, it caught a real bug. So today, **before you ask for any review**, you must already have:
1. run `uv run ruff check`, `uv run mypy src tests` and `uv run pytest`;
2. pasted the output into your message, including the red parts;
3. said in one line what you **expected** to happen instead.

A question that comes with a failing test and an expectation gets a much better answer than "is this right?", and half the time you'll have answered it yourself by writing the line.

---

## 1. Reading (≈30 min)

1. **Fluent Python 2e, [ch. 17 "Iterators, Generators, and Classic Coroutines"](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch17.html)** (25 min):
   - read *Why Sequences Are Iterable: The iter Function* and *Iterables Versus Iterators*;
   - read *Sentence Classes with \_\_iter\_\_* through *How a Generator Works*;
   - read *Lazy Sentences* and *Subgenerators with yield from* (the opening example only);
   - skim the tables in *Generator Functions in the Standard Library*, so you know `itertools` exists;
   - **stop before *Classic Coroutines*.**
2. **[`itertools` docs](https://docs.python.org/3/library/itertools.html)** (5 min): read the entries for [`count`](https://docs.python.org/3/library/itertools.html#itertools.count), [`islice`](https://docs.python.org/3/library/itertools.html#itertools.islice), [`pairwise`](https://docs.python.org/3/library/itertools.html#itertools.pairwise) and [`batched`](https://docs.python.org/3/library/itertools.html#itertools.batched). **Don't read the "Itertools Recipes" section until you've submitted:** it contains a finished `sliding_window`.

### 1.1 Java map

| Python | Java | Note |
| --- | --- | --- |
| iterable (has `__iter__`) | `Iterable<T>` | Anything a `for` loop accepts |
| iterator (has `__next__`) | `Iterator<T>` | `next(it)` ≈ `it.next()`; the end is signalled by raising `StopIteration`, not `hasNext()` |
| generator function (`yield`) | no direct equivalent | It's like writing an `Iterator` class whose `next()` resumes where it left off, with the bookkeeping done for you |
| `yield from other` | a loop that re-yields each item of `other` | Delegation: "hand out everything `other` hands out" |
| `itertools.batched(xs, 3)` | Guava `Iterables.partition` | Yields tuples |

### 1.2 The one idea, stated plainly

```
def count_up(n):
    print("start")
    for i in range(n):
        yield i
    print("end")
```
`g = count_up(2)` prints **nothing**: the body hasn't started. `next(g)` prints `start` and returns `0`, then pauses at the `yield`. A second `next(g)` returns `1`. A third `next(g)` prints `end` and raises `StopIteration`, because the body has run off its end. A `for` loop is just "call `next` until `StopIteration`".

Two consequences you'll test today:
- **A generator does no work until asked.** That's why it can read an infinite source, and why it uses constant memory (Day 8).
- **Errors are lazy too.** A `raise ValueError` at the top of a generator function does **not** happen when you call the function. It happens on the first `next`. (See §4, Common failure.)

---

## 2. Project

### Skeleton (signatures only; the bodies are yours)

```python
# src/pyds/days/day12_generators/batching.py
from collections.abc import Iterable, Iterator, Sequence

def sliding_window(items: Iterable[float], k: int) -> Iterator[tuple[float, ...]]: ...
def batches(items: Sequence[float], batch_size: int, *,
            shuffle: bool = False, seed: int | None = None) -> Iterator[list[float]]: ...
def epochs(items: Sequence[float], batch_size: int, n_epochs: int, *,
           shuffle: bool = True, seed: int = 0) -> Iterator[list[float]]: ...
```
Every function is a generator: each one contains `yield` (or `yield from`) and no `return` of a list. There's **no module-level state.**

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

```
it = iter([10, 20]); next(it), next(it)
next(it)
g = (x * x for x in range(3)); list(g), list(g)
def count_up(n):
    print("start")
    for i in range(n):
        yield i
    print("end")
g = count_up(2)
next(g), next(g)
list(count_up(2))
import itertools
list(itertools.islice(itertools.count(5), 3))
list(itertools.pairwise("abcd"))
list(itertools.batched(range(7), 3))
def outer():
    yield 0
    yield from range(1, 3)
list(outer())
```
Explain each miss in one sentence. Pay attention to *when* `start` is printed.

### Part A: tests first (10 min)

Start `tests/test_batching.py` with the **import** of your three functions. Run pytest and see the `ImportError` before you write any function. Then write these tests. Each one says what it checks:

**`sliding_window`**
1. Table test: `([1, 2, 3, 4], 2)` gives `[(1, 2), (2, 3), (3, 4)]`; `([1, 2, 3], 3)` gives `[(1, 2, 3)]`; `([1, 2], 3)` gives `[]` (a window longer than the data yields nothing); `([], 2)` gives `[]`.
2. **Oracle:** for `k = 2`, it equals `list(itertools.pairwise(data))` on a list of 10 numbers.
3. **It's lazy:** `list(itertools.islice(sliding_window(itertools.count(), 3), 3))` gives `[(0, 1, 2), (1, 2, 3), (2, 3, 4)]`. `count()` never ends, so this only finishes if your function really is lazy. Building a list first would hang forever. (Press Ctrl-C if it does; that *is* the test failing.)
4. **It accepts a one-shot iterator:** it works on `iter([1, 2, 3])`, not just on lists.
5. `k = 0` raises `ValueError`. Read §4 before you write this one.

**`batches`**
6. **Oracle, no shuffle:** `list(batches(data, 3))` equals `[list(b) for b in itertools.batched(data, 3)]` for 7 items. The last batch is shorter, and that's intended.
7. **Shuffle keeps every item exactly once:** flatten all batches and sort; you get back the sorted input.
8. **Same seed, same order. Different seed, different order** (on 10 items).
9. **It doesn't modify its input:** after a shuffled run, the original list is unchanged (Day 4 aliasing). `random.shuffle` works *in place*, which is exactly the danger.

**`epochs`**
10. 1,000 items, `batch_size=32`, `n_epochs=5` gives exactly **160** batches: 32 per epoch, the last one with 8 items.
11. The first batch of epoch 1 differs from the first batch of epoch 0, so each epoch reshuffles.

**Prove it can fail:** once everything is green, make `batches` shuffle `items` directly instead of a copy, and confirm test 9 goes red. Note it in Notes, then undo it.

### Part B: the generators (20 min)

**B1. `sliding_window(items, k)`.** In English:
1. If `k <= 0`, raise `ValueError`.
2. Keep the current window as a tuple, starting empty.
3. For each item, make a **new** tuple: the old window with the item added at the end, keeping only the last `k` elements. Negative slicing from Day 6 does that in one step.
4. Once the window is exactly `k` long, `yield` it. A tuple is immutable, so the caller can keep it safely while you build the next one. (Notes: why would yielding a *list* that you then keep modifying be a bug? Day 4 again.)

**B2. `batches(items, batch_size, *, shuffle, seed)`.** In English:
1. If `batch_size <= 0`, raise `ValueError`.
2. Make a list of **positions** `0 .. len(items) - 1`. If `shuffle` is true, shuffle **that list** with `random.Random(seed).shuffle(...)`. You never touch `items` itself.
3. Step through the positions in chunks of `batch_size` (`range` with a step), and `yield` a new list of the items at those positions.

Use exactly this shuffle (a `random.Random(seed)` object shuffling the list of positions), so your Part C numbers match the reference.

**B3. `epochs(items, batch_size, n_epochs, *, shuffle, seed)`.** Loop over epoch numbers `e = 0 .. n_epochs - 1`, and `yield from` the batches for that epoch with seed `seed + e`. That's two lines. `yield from` means "hand out every batch that generator hands out, then continue". Notes: what goes wrong if every epoch uses the same `seed`?

### Part C: a tiny training loop (10 min, `run_training.py` and Notes)

This is the shape of every gradient-descent loop, with the model reduced to one number. We'll "learn" a dataset's mean from mini-batches:

1. Make the data: `rng = random.Random(12)`, then 1,000 values from `rng.gauss(50, 10)`. Print their true mean.
2. Start with `theta = 0.0`. For each batch from `epochs(data, 32, 5, shuffle=..., seed=12)`, update `theta = theta + 0.1 * (mean(batch) - theta)`. That's "move 10% of the way toward what this batch says". Print `theta` at the end of each epoch: you get 32 batches per epoch, so count them, or loop over epochs yourself and use `batches` inside.
3. Run it three ways and paste all three results:
   - **shuffled data, `shuffle=True`**
   - **sorted data, `shuffle=False`**
   - **sorted data, `shuffle=True`**

   Sort with `sorted(data)`, which makes a new list.

**Reference (Python 3.14):** the true mean is **50.23**. Shuffled data ends near **50.6**. Sorted data with no shuffle ends at **59.8**, nearly 10 off. Sorted data with shuffling ends near **49.3**.

**Data reasoning (Notes):**
- Why does "sorted, no shuffle" end so high? Which batches does the model see *last* in every epoch? Real datasets are often sorted (by date, by user, by label) without anyone saying so.
- Shuffled runs end near the true mean, but not on it, and they wobble from epoch to epoch. What in the update rule causes the wobble, and what would a smaller learning rate trade away?
- Why reshuffle each epoch (B3) rather than shuffle once?

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run python src/pyds/days/day12_generators/run_training.py
```
All pass or run. Paste the output into Notes. Make one commit for Day 12.

### Stretch

- **S1.** `sliding_window` builds a new tuple of length `k` for every item, which is O(k) per step. Rewrite the buffer with [`collections.deque(maxlen=k)`](https://docs.python.org/3/library/collections.html#collections.deque) and yield `tuple(buffer)`. Time both with `k = 1000` on 100,000 items. Is the per-item cost really different, given that you still build a tuple?
- **S2.** Add `drop_last: bool = False` to `batches`, as PyTorch's `DataLoader` has. Why do some models want every batch to be exactly the same size?
- **S3.** Now read the itertools recipe `sliding_window` and compare it with yours line by line. What did it do that you didn't?

---

## 3. Project references

- Iterators: [iterator types](https://docs.python.org/3/library/stdtypes.html#iterator-types), [`iter`](https://docs.python.org/3/library/functions.html#iter), [`next`](https://docs.python.org/3/library/functions.html#next), [`StopIteration`](https://docs.python.org/3/library/exceptions.html#StopIteration); [Tutorial §9.8 Iterators](https://docs.python.org/3/tutorial/classes.html#iterators) and [§9.9 Generators](https://docs.python.org/3/tutorial/classes.html#generators)
- [`yield` expressions](https://docs.python.org/3/reference/expressions.html#yield-expressions) (including `yield from`); [Fluent Python ch. 17](https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/ch17.html)
- Typing: [`collections.abc.Iterator`, `Iterable`, `Sequence`](https://docs.python.org/3/library/collections.abc.html); [annotating generators](https://mypy.readthedocs.io/en/stable/kinds_of_types.html#generators)
- [`itertools`](https://docs.python.org/3/library/itertools.html): `count`, `islice`, `pairwise`, `batched` (tests only)
- [`random.Random`](https://docs.python.org/3/library/random.html#random.Random), [`shuffle`](https://docs.python.org/3/library/random.html#random.shuffle) (in place!), [`gauss`](https://docs.python.org/3/library/random.html#random.gauss)
- [`range` with a step](https://docs.python.org/3/library/stdtypes.html#range); [negative slicing](https://docs.python.org/3/tutorial/introduction.html#text) (Day 6)
- [`statistics.fmean`](https://docs.python.org/3/library/statistics.html#statistics.fmean) (or your Day 5 `mean`); [`sorted`](https://docs.python.org/3/library/functions.html#sorted) returns a new list
- pytest: [`pytest.raises`](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions)
- [`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque) (S1)

## 4. Common failure to expect

**The test for an error that never fires.**
```
with pytest.raises(ValueError):
    sliding_window([1, 2], 0)
```
This **fails**: pytest reports "DID NOT RAISE". Calling a generator function only *creates* the generator; none of its body has run yet, including your `if k <= 0: raise`. The error appears on the first `next`. So inside the `with` block you must *consume* it, for example with `list(...)` or `next(...)`. That's §1.2's laziness again, and it's the single most common generator surprise. (Production libraries sometimes validate eagerly in a plain function and then return an inner generator, for exactly this reason. Note it as a design option; you don't need it today.)

The second most common: **iterating a generator twice.** The second `list(g)` is `[]` (Part 0). If a test reuses one generator object for two assertions, the second assertion sees nothing.

## To submit

Say "Submit Day 12". Notes.md (in `days/day12_generators/`):
- minutes per part;
- Part 0 predictions vs actuals;
- the first `ImportError`;
- which test caught the deliberate break;
- the B1 list-vs-tuple answer and the B3 same-seed answer;
- the three Part C runs and the three data-reasoning answers;
- the four command outputs;
- what broke;
- one doubt.
