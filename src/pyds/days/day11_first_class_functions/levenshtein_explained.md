# Levenshtein distance, from the definition to `d(i, j)`

A companion to Day 11, Part B. It explains the *why*: what the function computes, why the recursion has exactly three branches, why the naive version is slow, and what the cache stores. It has no finished code for `levenshtein_naive` or `levenshtein`. Turning these ideas into Python is your part.

---

## 1. The definition, stated precisely

Your version ("the number of changes to make two words match") is close, but it's missing the word that makes it a distance:

> The Levenshtein distance between `a` and `b` is the **minimum** number of single-character edits that turn `a` into `b`. An edit is one of:
> - **insert** one character,
> - **delete** one character,
> - **substitute** one character for another.

"Minimum" matters because there are always *many* ways to turn one word into another. You could delete every letter of `a` and then type `b` from scratch: that always works, and it costs `len(a) + len(b)`. The distance is the cheapest of all the possible ways.

**Example: `"cat"` → `"cut"`.**
- Substitute `a` with `u`: **1 edit**.
- Or delete `a`, then insert `u`: 2 edits. That works, but it isn't minimal.
- The distance is **1**.

**What it is not:**
- It's not "how many positions differ". That's Hamming distance, which only works for equal-length strings. `"book"` and `"books"` differ at no position you can line up, yet their distance is 1 (one insertion).
- It's not case-insensitive. `"B"` and `"b"` are different characters, which is why `best_match` normalizes first.
- A swap of two adjacent letters is **not** one edit. `"clohting"` → `"clothing"` costs 2: two substitutions, `h→t` and `t→h`. (Stretch S1 adds swaps as a fourth edit.)

**Free sanity checks** (good test material):
- `distance(a, a) == 0`
- `distance(a, b) == distance(b, a)`. Every insertion one way is a deletion the other way.
- `distance("", b) == len(b)`: you can only insert.
- The distance is at least `abs(len(a) - len(b))`, because each edit changes the length by at most 1.
- The distance is at most `max(len(a), len(b))`: substitute along the shorter word, then insert or delete the rest.

---

## 2. Seeing edits as an alignment

Write the two words one above the other, using `-` for a gap, so that every column is one of four things:

| Column | Meaning | Cost |
| --- | --- | --- |
| `x` over `x` | keep (letters match) | 0 |
| `x` over `y` | substitute | 1 |
| `x` over `-` | delete `x` from `a` | 1 |
| `-` over `y` | insert `y` into `a` | 1 |

The cost of an alignment is the number of columns that aren't "keep". The distance is the **cheapest alignment**.

**`"flaw"` → `"lawn"`:**
```
a:  f l a w -
b:  - l a w n
    D . . . I      cost 2  (delete f, insert n)
```
Another alignment is
```
a:  f l a w
b:  l a w n
    S S S S        cost 4
```
It's valid, but more expensive. The distance is **2**.

---

## 3. Why looking at the *last* column gives exactly three options

This is the key idea, and the reason the recursion works. Take the **cheapest** alignment of `a` and `b`, whatever it is, and look only at its **last column**. That column can only be one of three things:

1. **`a`'s last letter over a gap.** The last letter of `a` was **deleted**. Everything before that column is an alignment of *`a` without its last letter* with *all of `b`*.
   Cost = distance(`a[:-1]`, `b`) + 1
2. **A gap over `b`'s last letter.** The last letter of `b` was **inserted**. Everything before is an alignment of *all of `a`* with *`b` without its last letter*.
   Cost = distance(`a`, `b[:-1]`) + 1
3. **`a`'s last letter over `b`'s last letter.** They were **kept** if equal, or **substituted** if different. Everything before is an alignment of *both words without their last letters*.
   Cost = distance(`a[:-1]`, `b[:-1]`) + (0 if the last letters are equal, else 1)

There is no fourth possibility: a column is either letter/gap, gap/letter or letter/letter (gap/gap is pointless). We don't know *which* of the three the best alignment uses, so we compute all three and take the **minimum**. That's the whole recursion.

Each option leaves a **smaller version of the same problem** (one or both words got shorter). That's what makes it recursive: a big question is answered in terms of slightly smaller questions of the same kind.

**When does it stop?** When one word is empty. Then there's no choice left:
- distance(`""`, `b`) = `len(b)`: insert every letter;
- distance(`a`, `""`) = `len(a)`: delete every letter.

### A small trace: `"hi"` → `"ha"`

The last letters are `i` and `a`, which are different.
- Delete `i`: distance(`"h"`, `"ha"`) + 1. That inner distance is 1 (insert `a`), so this option costs **2**.
- Insert `a`: distance(`"hi"`, `"h"`) + 1. That inner distance is 1 (delete `i`), so this option costs **2**.
- Substitute `i`→`a`: distance(`"h"`, `"h"`) + 1. The inner distance is 0 (its last letters match, and then both words are empty), so this option costs **1**.

The minimum of 2, 2 and 1 is **1**. That's correct: one substitution.

Now do the spec's `"ab"` → `"b"` the same way, by hand, before you write any code. You should get 1, by the **delete** branch.

---

## 4. Naming the sub-problems: `d(i, j)`

Every sub-problem in section 3 has the same shape: "the distance between a **beginning** of `a` and a **beginning** of `b`". You never need the middle or the end of a word, only prefixes. So a sub-problem is fully described by **two numbers**:

> `d(i, j)` = the distance between the first `i` letters of `a` and the first `j` letters of `b`.
> In Python terms: distance(`a[:i]`, `b[:j]`).

The answer you want is `d(len(a), len(b))`, both whole words.

Translate section 3 into this notation:

| Slicing version | Index version |
| --- | --- |
| `a` is empty | `i == 0` |
| `a[:-1]` (drop the last letter) | `i - 1` |
| the last letter of `a` | `a[i - 1]` (prefix of length `i`, so its last index is `i - 1`) |
| distance(`a[:-1]`, `b`) | `d(i - 1, j)` |
| distance(`a`, `b[:-1]`) | `d(i, j - 1)` |
| distance(`a[:-1]`, `b[:-1]`) | `d(i - 1, j - 1)` |

`a[i - 1]` is the off-by-one to watch. `i` is a *length*, not an index. Getting it wrong gives an `IndexError` or quietly compares the wrong letters, and your table test will catch it.

Why bother with indices? Two reasons: integers are cheap to cache, and they make the grid below possible. Slicing also builds a new string on every call.

---

## 5. The grid: every sub-problem at once

There are only `(len(a) + 1) × (len(b) + 1)` possible `(i, j)` pairs, because `i` runs from 0 to `len(a)` and `j` from 0 to `len(b)`. Lay them out in a table, with rows for prefixes of `a` and columns for prefixes of `b`. Here it is for `a = "flaw"` and `b = "lawn"`:

|       | `""` | l | a | w | n |
| ---   | ---  | --- | --- | --- | --- |
| `""`  | 0 | 1 | 2 | 3 | 4 |
| f     | 1 | 1 | 2 | 3 | 4 |
| l     | 2 | 1 | 2 | 3 | 4 |
| a     | 3 | 2 | 1 | 2 | 3 |
| w     | 4 | 3 | 2 | 1 | **2** |

The cell in row `i`, column `j` is `d(i, j)`. The answer is the bottom-right cell: **2**.

**How each cell is filled:**
- The top row and left column are the base cases: `d(0, j) = j` and `d(i, 0) = i`.
- Every other cell looks at three neighbours:
  - the cell **above**, `d(i-1, j)`, plus 1 (delete);
  - the cell to the **left**, `d(i, j-1)`, plus 1 (insert);
  - the cell **diagonally up-left**, `d(i-1, j-1)`, plus 0 if row letter = column letter, else 1 (keep or substitute).

  The cell gets the smallest of the three.

**Check two cells yourself:**
- Row `l`, column `l` (`d(2, 1)` = distance(`"fl"`, `"l"`)): the letters match, so the diagonal gives `d(1, 0) + 0 = 1`. The cell above gives `d(1, 1) + 1 = 2`, and the cell to the left gives `d(2, 0) + 1 = 3`. The minimum is **1**: delete `f`.
- Row `w`, column `n` (the answer): `w` ≠ `n`. The diagonal gives `d(3, 3) + 1 = 3`, the cell above gives `d(3, 4) + 1 = 4`, and the cell to the left gives `d(4, 3) + 1 = 2`. The minimum is **2**.

**Read the path back.** From the bottom-right cell, step to whichever neighbour produced the minimum. A step left is an insert, a step up is a delete, and a diagonal step is a keep or substitute. For `flaw`/`lawn` you go left (insert `n`), three diagonal keeps (`w`, `a`, `l`), then up (delete `f`). That's exactly the alignment from section 2.

**Exercise:** fill in the grid for `"kitten"` → `"sitting"` (7 rows × 8 columns, including the empty prefixes). The bottom-right cell must be **3**: substitute k→s, substitute e→i, insert g. If yours isn't, find the first cell that disagrees with the rule.

---

## 6. Why the naive recursion is so slow

The naive version computes section 3 literally: each call makes **three** more calls, and it never remembers anything. Many of those calls ask the **same question**.

For `"flaw"` → `"lawn"` the grid has only **25** distinct sub-problems, but the naive recursion makes **481** calls. The sub-problem distance(`"f"`, `"l"`) alone is computed **63 times**.

Each extra letter multiplies the work:

| `n` letters in each word | naive calls | distinct sub-problems `(n+1)²` |
| --- | --- | --- |
| 3 | 94 | 16 |
| 4 | 481 | 25 |
| 5 | 2,524 | 36 |
| 6 | 13,483 | 49 |
| 8 | 398,593 | 81 |
| 10 | 12,146,179 | 121 |

The distinct work grows like n²; the naive work grows by about **5×** per letter (exponential). That's the growth factor B2 asks you to measure with a clock. For 20-letter words the naive version would run for longer than you'd wait, while the grid has only 441 cells.

---

## 7. What the cache does

`@lru_cache` on `d(i, j)` means: the **first** time `d` is called with a particular `(i, j)`, run it and store the result. Every later call with the same `(i, j)` returns the stored value immediately, with no recursion.

So each cell of the grid is computed **once**. The recursion still *asks* the same questions; it just doesn't *re-answer* them. The 481 calls for `flaw`/`lawn` collapse to 25 computations, plus some cheap lookups. This technique is called **memoization**, and it's how a top-down recursion becomes as fast as filling in the table.

**Why `d` lives inside `levenshtein` (the closure):**
- `d` takes only `i` and `j`. It reads `a` and `b` from the enclosing function, so the cache key is just two small integers.
- Each call to `levenshtein(a, b)` defines a **new** `d` with a **new, empty** cache, built for *those* two words. When the call returns, the cache is thrown away.
- If `d` were at module level and took only `(i, j)`, the cache would mix up results for different words: `d(2, 1)` for `flaw`/`lawn` and `d(2, 1)` for `kitten`/`sitting` would look identical to the cache. That's the same failure as Day 10's global id set: state that outlives the call it belongs to.

---

## 8. From here to your code

You now have everything B1 and B3 need, in words:
- **B1 (naive):** base cases when either word is empty; otherwise the minimum of the three options from section 3, using slicing.
- **B3 (cached):** the same three options, written with `i` and `j` (section 4's translation table), in an inner function decorated with `@lru_cache(maxsize=None)`, called once with the two full lengths.
- **Tests:** section 1's sanity checks, plus the grid answers: `flaw`/`lawn` = 2 and `kitten`/`sitting` = 3. The naive and cached versions must agree on every case.

If a result comes out wrong, fill in the grid for that pair by hand and compare it with your function's `d(i, j)` for small `i` and `j`. The first cell that disagrees shows you which rule is wrong.
