# Day 10: Files, `pathlib`, context managers, `csv` and `json`

Expands the syllabus's Day 10 brief: *convert a JSON Lines dataset to CSV with a hand-written schema check; bad rows go to a reject file.* Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** write the most common program in data engineering, a converter that reads messy records, keeps the good ones and *accounts for* every bad one. The skill is not the reading and writing. It's being able to say exactly how many rows came in, how many went out, and why each missing row is missing.

**Honest time estimate:** reading ~35 min, project ~45 min (5 warm-up + 10 tests first + 20 code + 10 reconcile and Notes).

**Where things go** (follow your own layout; just be consistent):
- the module `pyds.convert`, in `src/pyds/convert.py` or your `days/` equivalent;
- tests in `tests/test_convert.py`;
- the generator, data and Notes in `days/day10_files/`.

**Process changes, from yesterday's review session.** Each of these is a bug you actually hit:
1. **Prove every test can fail (Addition).** Your `top_k` test asserted `"the" not in top_k(...)`. That compares a string with tuples, so it passed for three broken versions of the function. Today, every test must be seen **red** once, on purpose (Part A, step 3).
2. **Run `uv run mypy src tests` after every edit,** not only at the end. It would have caught `list.difference` before you ran anything.
3. **Build new; never mutate what you're iterating.** That was `del count`, then `del counts[word]` inside the loop, then the two-pass list that reordered tokens. Today's converter builds each output row fresh and never edits the record it's reading.
4. **Debug a pipeline one stage at a time.** `asciize` destroyed the text before your tokenizer ever saw it. Part C makes you reconcile each stage's counts.

---

## 1. Reading (≈35 min)

1. **Python Tutorial [§7.2 Reading and Writing Files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files)**, all of it, including [§7.2.2 Saving structured data with json](https://docs.python.org/3/tutorial/inputoutput.html#saving-structured-data-with-json) (15 min).
2. **Python for Data Analysis 3e, [ch. 3](https://wesmckinney.com/book/python-builtin.html), section 3.3 *Files and the Operating System*** (10 min). The table of file modes and the bytes-vs-text discussion are the parts that matter.
3. **The [`csv` module](https://docs.python.org/3/library/csv.html)** (10 min): read the opening, [`csv.writer`](https://docs.python.org/3/library/csv.html#csv.writer), [`DictWriter`](https://docs.python.org/3/library/csv.html#csv.DictWriter), [`DictReader`](https://docs.python.org/3/library/csv.html#csv.DictReader), and **the footnote about `newline=''`**. Skim dialects.

### 1.1 Java map

| Python | Java | Note |
| --- | --- | --- |
| `with open(p) as f:` | try-with-resources | The file is closed when the block exits, **even on an exception** |
| `Path("data") / "x.csv"` | `Path.of("data").resolve("x.csv")` | `/` joins paths; works on every OS |
| `for line in f:` | `BufferedReader.readLine()` loop | Lazy, one line at a time (Day 8) |
| `json.loads(s)` | Jackson `readTree` | Returns plain `dict`/`list`/`str`/`int`/`float`/`bool`/`None`, with no classes and **no validation** |
| `csv.DictWriter` | OpenCSV `CSVWriter` | Handles quoting of commas, quotes and newlines for you |
| `isinstance(x, int)` | `x instanceof Integer` | **But** `bool` is a subclass of `int` in Python, so `isinstance(True, int)` is `True` |

### 1.2 Four traps in data file I/O

1. **The default encoding is your machine's locale, not UTF-8.** It happens to be UTF-8 on your Mac and is often not on Windows or in containers. **Always pass `encoding="utf-8"`.** This dataset contains *São Paulo*, *Zürich* and *Kraków*, so the mistake would show up as mojibake or a `UnicodeDecodeError`.
2. **Never build CSV with `",".join(...)`.** One city in this dataset is `Washington, D.C.`. A hand-joined row gets an extra column, and every column after it shifts silently. The `csv` module quotes the field for you. Open CSV files with `newline=""` so the module controls the line endings (the footnote explains why).
3. **JSON's types are not your schema.** `json.loads` happily returns `True` for `true`, `None` for `null`, and `int` or `float` depending on whether a decimal point was written: `12` and `12.0` are different types. By default it also accepts the **non-standard** tokens `NaN` and `Infinity`. Parsing proves the line is JSON, not that it's a ride.
4. **`bool` is an `int`.** `isinstance(True, int)` is `True`, and `1 <= True <= 5` is `True`. A rating validator written the obvious way accepts `"rating": true` as a 1-star rating. That's a data-corruption bug that no exception will ever reveal.

---

## 2. Project (≈45 min)

**Setup.** Copy the provided generator [make_rides_jsonl.py](/mnt/project-files/lessons/day10/make_rides_jsonl.py) into `days/day10_files/` and run it:
```
uv run python src/pyds/days/day10_files/make_rides_jsonl.py
```
It writes `data/rides.jsonl` (20,000 lines, ~2.9 MB) and prints a **manifest**: how many defects of each kind it injected. Keep that output; it's your oracle in Part C. The generator is provided course material, not graded work. Read it anyway: knowing how the bad rows were made is part of the job. Add `data/` to `.gitignore` *for this folder's real path*. Your current pattern `days/*/data/` doesn't match `src/pyds/days/...`.

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

```
from pathlib import Path
p = Path("data") / "rides.jsonl"
p.name, p.stem, p.suffix, p.parent, p.with_suffix(".csv")
import json
type(json.loads("12")), type(json.loads("12.0"))
json.loads("true"), json.loads("null"), json.loads("NaN")
json.loads('{"a": 1, "a": 2}')
json.dumps({"city": "Zürich"}), json.dumps({"city": "Zürich"}, ensure_ascii=False)
isinstance(True, int), 1 <= True <= 5
float("nan") >= 0, not (float("nan") < 0)
import csv, io
buf = io.StringIO(); csv.writer(buf).writerow(["Washington, D.C.", 'say "hi"', None, 1.0]); buf.getvalue()
with open("/tmp/x.txt", "w", encoding="utf-8") as f: f.write("hi")
f.closed
```
Explain each miss in one sentence. The NaN pair and the line ending that `csv.writer` produced are the ones most people get wrong.

### Part A: tests first (10 min)

The rule-checker is a **pure function**, so it's easy to test: `validate_ride(obj: object) -> list[str]` returns a list of error messages, and an **empty list means the record is valid**. Each message starts with the field name and a colon, for example `"rating: out of range"`. Assert on the **field name** (`msg.startswith("rating")`), not on your exact wording, so you can reword messages without breaking tests.

1. In `tests/test_convert.py`, write a table of `(name, record, fields_expected_in_errors)` cases and one loop test, as you did on Day 9 (with the name in the assertion message). At minimum:

| Case | Record | Expected |
| --- | --- | --- |
| valid | a complete, correct ride (copy line 1 of the data) | `[]` |
| whole-number fare | `"fare": 12` (an `int`) | `[]` |
| no rating | `"rating": None` | `[]` |
| comma in city | `"city": "Washington, D.C."` | `[]` |
| not an object | `[1, 2, 3]` | one error, field `record` |
| missing key | a ride without `payment` | `payment` |
| unknown key | a valid ride plus `"tip": 2.0` | `tip` |
| string number | `"distance_km": "3.2"` | `distance_km` |
| **bool trap** | `"rating": True` | `rating` |
| out of range | `"rating": 7`; `"fare": -4.5`; `"distance_km": -1.0` | each its field |
| not finite | `"fare": float("inf")`; `"distance_km": float("nan")` | each its field |
| bad enum | `"payment": "crypto"` | `payment` |
| impossible date | `"started_at": "2026-02-30T08:15:00"` | `started_at` |
| two defects | bad payment **and** rating 7 | **both** fields: collect every error, don't stop at the first |

Build the variants from **one** valid base record with `{**BASE, "rating": True}`, which makes a new dict. Never edit `BASE` itself. (That's Process change 3, and an aliasing bug from Day 4 if you get it wrong.)

2. Add one **file-level** test for `convert` using pytest's [`tmp_path`](https://docs.pytest.org/en/stable/how-to/tmp_path.html) fixture. Write a 6-line JSONL file containing two valid rides (one of them in `Washington, D.C.`), a blank line, a truncated line, a duplicate `ride_id` and a `"rating": true`. Convert it, then assert:
   - the counts are written 2, rejected 3, blank 1;
   - reading the CSV back with `csv.DictReader` gives exactly the two valid `ride_id`s, in order, and the comma city comes back intact;
   - the reject file has 3 lines, and each one parses as JSON with keys `line`, `errors` and `raw`.
3. **Prove the tests can fail (Addition).** Once Part B is green, break the code on purpose three times, and each time check that a test goes red: remove the `bool` exclusion, remove the finiteness check, and change the CSV writing to `",".join(...)`. Record in Notes which test caught each one. If nothing goes red, the test is broken. Fix it.

Run pytest now: an `ImportError` is the correct starting point.

### Part B: `pyds.convert` (from the brief, 20 min)

**B1. The schema, written by hand as module constants.** It's just the rules below, not a library.

| Field | Rule |
| --- | --- |
| `ride_id` | `int` (not `bool`), > 0, unique across the file |
| `started_at` | `str` that [`datetime.fromisoformat`](https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat) accepts |
| `city` | non-empty `str` |
| `distance_km` | `int` or `float` (not `bool`), finite, ≥ 0 |
| `fare` | `int` or `float` (not `bool`), finite, > 0 |
| `payment` | one of `card`, `cash`, `app` (a `frozenset`, as with Day 7's stop words) |
| `rating` | `None`, or an `int` (not `bool`) from 1 to 5 |

Every field is **required**. A missing key is an error even for `rating`, because `null` and "absent" are different facts. **Unknown keys are errors** (a strict schema). Keep the field names in a tuple `FIELDS` in output column order; the CSV header comes from it.

**B2. `validate_ride(obj: object) -> list[str]`.** In English:
1. If `obj` isn't a `dict`, return one `record:` error immediately. There's nothing else to check.
2. Start an empty error list. Add a `missing` error for each field in `FIELDS` that isn't in `obj`, and an `unknown field` error for each key in `obj` that isn't in `FIELDS`.
3. For each field that *is* present, apply its rule and add at most one error for it. Write a small helper such as `_is_number(x: object) -> bool` so the bool exclusion lives in **one** place.
4. Return the list. The function never modifies `obj`.

Checking uniqueness of `ride_id` needs memory of earlier rows, so it **can't** go in a pure per-record function. It belongs in `convert`. Notes question: why is that split better design than giving `validate_ride` a `seen` parameter?

**B3. `convert(src: Path, out_csv: Path, rejects: Path) -> dict[str, int]`.** It returns the counts `written`, `rejected` and `blank`. In English:
1. Open all three files in **one** `with` statement (see [the `with` statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement): several context managers can share it, in parentheses). Each needs `encoding="utf-8"`, and the CSV also needs `newline=""`.
2. Create a `csv.DictWriter(..., fieldnames=FIELDS)` and write the header.
3. Loop `for line_no, line in enumerate(src_file, start=1):`. This streams the file, as on Day 8. **Never** call `readlines()` or build a list of records.
4. Blank or whitespace-only line: count it as `blank` and `continue`. It's not data, so it's not a reject.
5. Parse with `json.loads` inside `try` / `except json.JSONDecodeError`. Catch **only** that exception, never a bare `except`. An `else:` block on the `try` is the cleanest place for "parsed fine, now validate".
6. If the record is valid, check its `ride_id` against a `set` of ids already written. Rule: **the first occurrence wins**; later ones are rejected as `ride_id: duplicate`.
7. Valid: build a **new** row dict with `distance_km` and `fare` converted by `float(...)`, so the column is consistently `12.0` and never `12`. Write it. `None` becomes an empty cell automatically.
8. Rejected: write one JSON line `{"line": line_no, "errors": [...], "raw": original_line_without_newline}` to the reject file, with `ensure_ascii=False` so *Zürich* stays readable.

**B4.** `days/day10_files/run_convert.py`, with an `if __name__ == "__main__":` guard, builds the paths from `Path(__file__).parent / "data"`, calls `convert`, and prints the three counts.

### Part C: reconcile (10 min, Notes)

1. **Accounting.** Paste your three counts next to the manifest. They must satisfy `written + rejected + blank == 20,000`, and `rejected` must equal the manifest's total exactly. If they don't, don't guess: count the error *fields* in `rejects.jsonl` with a `Counter` and compare them with the manifest kind by kind (stage-by-stage debugging, Process change 4). Note that one manifest kind can map to several fields, for example `out_of_range`.
2. **Round trip.** Read your CSV back with `csv.DictReader`, streaming it. Report the number of rows, the number of rows whose city is exactly `Washington, D.C.`, and the mean fare to 4 decimal places. If the comma city count is wrong, your quoting is wrong.
3. **Data reasoning.**
   - Suppose you had skipped the finiteness check. What would the mean fare have been, and would anything have crashed to warn you?
   - `"distance_km": "3.2"` is obviously 3.2. Argue for **or** against coercing it instead of rejecting it, and name what you lose either way.
   - For a duplicate pair, why might "first wins" be the wrong rule for real ride data? What extra field would let you choose correctly?

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run python src/pyds/days/day10_files/run_convert.py
```
All pass or run. Paste the output into Notes. Make one commit for Day 10, and check with `git status` that no `data/` file is staged.

### Stretch

- **S1.** Make `convert` read `rides.jsonl.gz` too: [`gzip.open`](https://docs.python.org/3/library/gzip.html#gzip.open) in mode `"rt"` returns a text file object, so the rest of your code shouldn't change. Why not?
- **S2.** Write a summary `data/report.json` with [`json.dump`](https://docs.python.org/3/library/json.html#json.dump) (`indent=2`) containing the counts and a breakdown of error fields.
- **S3.** Pass `allow_nan=False` to `json.dumps` while writing your rejects. What happens on the `NaN` rows, and why do you need the *raw* line in the reject file anyway?

---

## 3. Project references

- Files: [`open`](https://docs.python.org/3/library/functions.html#open) (modes, `encoding`, `newline`); [Tutorial §7.2](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files); [the `with` statement](https://docs.python.org/3/reference/compound_stmts.html#the-with-statement)
- [`pathlib`](https://docs.python.org/3/library/pathlib.html): [`name`](https://docs.python.org/3/library/pathlib.html#pathlib.PurePath.name), [`stem`](https://docs.python.org/3/library/pathlib.html#pathlib.PurePath.stem), [`suffix`](https://docs.python.org/3/library/pathlib.html#pathlib.PurePath.suffix), [`parent`](https://docs.python.org/3/library/pathlib.html#pathlib.PurePath.parent), [`with_suffix`](https://docs.python.org/3/library/pathlib.html#pathlib.PurePath.with_suffix), [`Path.open`](https://docs.python.org/3/library/pathlib.html#pathlib.Path.open), [`Path.mkdir`](https://docs.python.org/3/library/pathlib.html#pathlib.Path.mkdir)
- [`json`](https://docs.python.org/3/library/json.html): [`loads`](https://docs.python.org/3/library/json.html#json.loads), [`dumps`](https://docs.python.org/3/library/json.html#json.dumps) (`ensure_ascii`, `allow_nan`), [`JSONDecodeError`](https://docs.python.org/3/library/json.html#json.JSONDecodeError), [the JSON-to-Python type table](https://docs.python.org/3/library/json.html#encoders-and-decoders), [JSON Lines format](https://jsonlines.org/)
- [`csv`](https://docs.python.org/3/library/csv.html): [`DictWriter`](https://docs.python.org/3/library/csv.html#csv.DictWriter) (`writeheader`, `writerow`), [`DictReader`](https://docs.python.org/3/library/csv.html#csv.DictReader)
- Validation helpers: [`isinstance`](https://docs.python.org/3/library/functions.html#isinstance) with a tuple of types; [`bool` is a subclass of `int`](https://docs.python.org/3/library/functions.html#bool); [`math.isfinite`](https://docs.python.org/3/library/math.html#math.isfinite); [`datetime.fromisoformat`](https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat)
- Errors: [`try` / `except` / `else`](https://docs.python.org/3/tutorial/errors.html#handling-exceptions)
- Dict merging for test variants: [`{**base, "k": v}`](https://docs.python.org/3/reference/expressions.html#dictionary-displays)
- [`enumerate`](https://docs.python.org/3/library/functions.html#enumerate) with `start=1`
- pytest: [`tmp_path`](https://docs.pytest.org/en/stable/how-to/tmp_path.html), [assertion messages](https://docs.pytest.org/en/stable/how-to/assert.html)

## 4. Common failure to expect

**Validating by converting.** The tempting check is `try: float(x)`. But `float("3.2")`, `float("nan")`, `float(True)` and `float("  7 ")` all succeed, so you'd accept a string, a NaN and a bool in one stroke. A converter that "fixes" input silently is the hardest kind of bug to find later, because nothing fails: the numbers are just wrong. Check the **type first** with `isinstance`, then the value. And remember that `bool` passes `isinstance(x, int)`.

## Reference results (verified on Python 3.14)

With the provided generator, unmodified: **written 18,946, rejected 1,021, blank 33.** Your output must match these exactly. If it doesn't, Part C step 1 tells you how to find out why.

## To submit

Say "Submit Day 10". Notes.md (in `days/day10_files/`):
- minutes per part;
- Part 0 predictions vs actuals;
- which test caught each of the three deliberate breaks;
- the uniqueness design answer;
- Part C's counts against the manifest, the round-trip numbers and the three data-reasoning answers;
- the four command outputs;
- what broke;
- one doubt.
