# Day 13: Exceptions: EAFP vs LBYL, custom exceptions, no checked exceptions

Expands the syllabus's Day 13 brief: *a robust CSV loader that logs, counts and quarantines malformed rows instead of dying.* Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** a loader that **survives bad rows and dies on bad situations**. A row with `N/A` for temperature is expected: set it aside, count it, log it, keep going. A missing file or a wrong header means you're reading the wrong thing entirely: stop loudly. Choosing which errors to catch, and which to let through, is the whole skill.

## What's new today (and what isn't)

- **One new design idea:** **detect in one place, handle in another.** A small function (`parse_row`) *raises* a specific exception when a row is bad. A separate loop (`load_readings`) *catches only that exception* and decides what to do. The parser never prints, counts or writes files, and the loop never inspects fields.
- **New syntax, each shown on its own in §1.3:** defining an exception class (`class RowError(LoaderError): pass`); `raise ... from err`; `csv.reader`; and three lines of `logging`.
- **Reused, nothing new:** `try` / `except` / `else` and `json`-style row rejection (Day 10); `math.isfinite` (Day 10); `datetime.fromisoformat` (Day 10); `NamedTuple` (you used it on Day 11); `Counter` (Day 7); `enumerate(..., start=)` (Day 10); `tmp_path` tests (Day 10); `pytest.raises` (Days 5 and 12).
- **Independent of Days 10–12.** Nothing here imports their code.

**Honest time estimate:** reading ~30 min, and a nominal 45-min project. At your recent pace, plan on **75–90 min**. Code goes in `src/pyds/days/day13_exceptions/loader.py` and `run_loader.py`, tests in `tests/test_loader.py`, Notes in `days/day13_exceptions/Notes.md`.

**Process rule from Day 12, still in force:** before asking for any review, paste your ruff, mypy and pytest output and say in one line what you expected.

---

## 1. Concepts and building blocks (read this before the project)

### 1.1 Python has no checked exceptions

In Java, `throws IOException` is part of a method's signature, and the compiler makes callers handle it. Python has nothing like that. **Any** function can raise **any** exception, and nothing forces anyone to catch it. Two consequences:
- You must **decide deliberately** what to catch. The tools won't remind you.
- An exception you don't catch travels up the call stack until something catches it or the program stops with a traceback. For a *programming bug*, that's what you want: a loud stop, not a silently wrong result.

### 1.2 EAFP versus LBYL

There are two styles for dealing with input that might be bad:
- **LBYL, "Look Before You Leap":** check first, then act. `if s.isdigit(): n = int(s)`.
- **EAFP, "Easier to Ask Forgiveness than Permission":** just try it, and handle the failure. `try: x = float(s)` / `except ValueError: ...`.

Python generally prefers EAFP for parsing, and here's the concrete reason: **writing a correct "is this a valid float?" check is surprisingly hard**, while `float()` already knows the answer.
```
"-3.5".isdigit()    # False: the minus sign and the dot aren't digits
"1e3".isdigit()     # False: but float("1e3") is 1000.0
float(" 21.5 ")     # 21.5: float() strips surrounding spaces
float("21,5")       # ValueError: a European decimal comma
float("nan")        # nan: parses fine, and is still not a usable temperature
```
An LBYL check would reject valid inputs (`-3.5`) or need dozens of rules. With EAFP, `float` is the authority. **The last line is the catch:** EAFP tells you whether something *parses*, not whether it's *sensible*. You still check range and finiteness afterwards (Day 10's lesson).

### 1.3 The building blocks, each on its own

**A. Defining your own exception.** It's a one-line class. You don't need anything else about classes yet:
```python
class LoaderError(Exception):      # the base for everything this module raises
    pass

class RowError(LoaderError):       # "this one row is bad; skip it"
    pass

class HeaderError(LoaderError):    # "this whole file is wrong; stop"
    pass
```
The name in parentheses is the parent. `except LoaderError` catches all three, while `except RowError` catches only bad rows. That's the point of the hierarchy: callers choose how broadly to catch. Raise one with a message: `raise RowError("temperature_c: not a number: 'N/A'")`. `str(err)` gives the message back.

**B. `raise ... from err`: translating an exception while keeping the cause.**
```python
try:
    value = float(text)
except ValueError as err:
    raise RowError(f"temperature_c: not a number: {text!r}") from err
```
The low-level `ValueError` becomes *your* `RowError`, which says which field was bad and why. `from err` keeps the original attached, so the traceback shows both. Callers now catch **one** exception type, whatever went wrong inside.

**C. `try` / `except` / `else`: the "nothing went wrong" branch.**
```python
try:
    reading = parse_row(fields)
except RowError as err:
    ...  # bad row: quarantine it
else:
    ...  # good row: keep it
```
Put **only** the risky call inside `try`. The success handling goes in `else`, so an unrelated bug in it isn't accidentally caught as a "bad row".

**D. `csv.reader`: a file as rows of strings.** Day 10 *wrote* CSV with `DictWriter`; reading is the mirror image:
```python
with path.open(encoding="utf-8", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)          # the first row: a list[str]
    for fields in reader:          # each later row: a list[str]
        ...
```
Quoted fields come back whole, so `"18,0"` arrives as the single string `'18,0'`. A blank line arrives as an **empty list** `[]`.

**E. Logging: three lines.** `print` is for program output, and logging is for *diagnostics* that can be switched up or down without editing code.
```python
import logging
logger = logging.getLogger(__name__)                 # once, at the top of the module
logger.warning("line %d: %s", line_no, err)          # in the loop
logging.basicConfig(level=logging.WARNING)           # once, in run_loader.py's __main__ only
```
The module-level `logger` is the accepted exception to "no module-level state": it's a named handle to the logging system, not data your function accumulates. Use `%d` / `%s` placeholders with arguments, not f-strings, so the message is only built if it will actually be shown.

---

## 2. Project

### Setup

Copy [readings.csv](/mnt/project-files/lessons/day13/readings.csv) into `src/pyds/days/day13_exceptions/data/` (and keep `data/` gitignored). It has 2,010 lines: one header, 2,000 sensor readings from 10 sensors (`S01`–`S10`), and 9 blank lines. The columns are `sensor_id,timestamp,temperature_c,humidity_pct`.

### The rules for a valid row

| Field | Rule |
| --- | --- |
| (whole row) | exactly 4 fields |
| `sensor_id` | non-empty after stripping spaces |
| `timestamp` | accepted by `datetime.fromisoformat` |
| `temperature_c` | parses with `float`, finite, from −50 to 60 inclusive |
| `humidity_pct` | parses with `float`, finite, from 0 to 100 inclusive |

The header must be exactly `["sensor_id", "timestamp", "temperature_c", "humidity_pct"]`. Anything else raises `HeaderError` and loading stops.

### Skeleton (signatures only; the bodies are yours)

```python
# src/pyds/days/day13_exceptions/loader.py
class LoaderError(Exception): ...
class HeaderError(LoaderError): ...
class RowError(LoaderError): ...

class Reading(NamedTuple):
    sensor_id: str
    timestamp: datetime
    temperature_c: float
    humidity_pct: float

def parse_number(text: str, name: str, low: float, high: float) -> float: ...
def parse_row(fields: list[str]) -> Reading: ...                       # raises RowError
def load_readings(src: Path, quarantine: Path) -> tuple[list[Reading], Counter[str]]: ...
```

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

```
"-3.5".isdigit(), "1e3".isdigit(), float("1e3"), float(" 21.5 ")
float("21,5")
float("nan"), float("nan") > 0, float("nan") <= 60
int("3.0")
class A(Exception): pass
class B(A): pass
try:
    raise B("boom")
except A as e:
    print(type(e).__name__, e)
import csv, io
list(csv.reader(io.StringIO('a,"1,5",c\r\n\r\nx,y\r\n')))
```
Explain each miss in one sentence. The `nan` comparisons explain why the range check alone isn't enough.

### Part A: tests first (10 min)

Start `tests/test_loader.py` with the **import** of `HeaderError`, `RowError`, `Reading`, `parse_row` and `load_readings`. Run pytest and see the `ImportError` first.

**`parse_row`** (pure, no files):
1. A valid row returns a `Reading` with the right types: a `datetime` and two `float`s.
2. `" 21.5 "` as temperature is **valid** (EAFP lets `float` decide).
3. `"-3.5"` as temperature is **valid**. An `isdigit` check would have rejected it.
4. Each of these raises `RowError`: 3 fields; 5 fields; temperature `""`; `"N/A"`; `"18,0"`; `"nan"`; `"85.0"`; humidity `"140.0"`; timestamp `"2026-12-32T10:00"`.
5. **The cause is kept:** for `"N/A"`, catch the `RowError` with `pytest.raises(RowError) as info`, then assert that `isinstance(info.value.__cause__, ValueError)`. This checks your `from err`.

**`load_readings`** (with `tmp_path`):

6. Write a small CSV: the header, 2 valid rows, 1 blank line, 1 `N/A` row, and 1 row with 3 fields. Assert that 2 readings come back, and that the counts are `loaded == 2`, `quarantined == 2` and `blank == 1`.
7. The quarantine file has a header plus 2 rows, and each row contains the original line number and a reason.
8. **A wrong header raises `HeaderError`**, and is *not* swallowed into the quarantine.
9. **A missing file raises `FileNotFoundError`.** The loader must not catch it: that's a bad *situation*, not a bad row.

**Prove it can fail, and find where it can't:** once green, make two temporary breaks, one at a time, and run the tests after each:
- in `parse_number`, delete the finiteness check. Test 4 (the `"nan"` case) should go red;
- change the loop's `except RowError` to `except Exception`. **Predict first:** which test goes red? Look at *where* `HeaderError` and `FileNotFoundError` are raised, inside or outside the `try`. You may find that **none** does. If so, write in Notes why no test can see this bug with today's data, and what situation *would* expose it (the Common failure in §4 describes one). An honest "my tests can't catch this" is a valid answer; knowing the blind spots of your tests is the skill.

Undo both.

### Part B: the code (20 min)

**B1. The exception classes and `Reading`:** copy them from the skeleton; they're complete. Each `...` body can stay as it is, or become `pass`.

**B2. `parse_number(text, name, low, high)`:**
1. Try `float(text)`. On `ValueError`, raise `RowError` with the field name and the bad text, **from** the original error (building block B).
2. If the value isn't finite, raise `RowError`.
3. If it's outside `low` to `high`, raise `RowError`.
4. Otherwise return it.

One helper serves both temperature and humidity, so the rules live in one place.

**B3. `parse_row(fields)`:**
1. If there aren't exactly 4 fields, raise `RowError`. Check this *before* unpacking, or the unpacking itself raises a `ValueError` you didn't plan for.
2. Unpack the four strings into names (Day 6 tuple unpacking).
3. Empty `sensor_id`: raise `RowError`.
4. Parse the timestamp with `fromisoformat`, translating its `ValueError` into a `RowError` (the same pattern as B2).
5. Return a `Reading` built with `parse_number` for the two numbers.

`parse_row` never logs, counts or touches a file. It only answers "valid `Reading`, or `RowError`".

**B4. `load_readings(src, quarantine)`:**
1. Open `src` for reading and `quarantine` for writing in one `with` (Day 10). Both need `encoding="utf-8"` and `newline=""`.
2. Make a `csv.reader` for `src` and a `csv.writer` for `quarantine`. Read the header with `next(reader, None)`. If it isn't the expected header, raise `HeaderError`.
3. Write the quarantine header: `line`, `reason`, then the four column names.
4. Loop `for line_no, fields in enumerate(reader, start=2):` (line 1 is the header). The counts and the readings list are local variables, created here, inside the function.
   - An empty list: count `blank`, `continue`.
   - `try` `parse_row(fields)`, `except RowError as err`, `else` (building block C).
   - **On `RowError`:** count `quarantined`, `logger.warning(...)` with the line number and `err`, and write `[line_no, str(err), *fields]` to the quarantine file. (`*fields` spreads the list into the row.)
   - **In `else`:** append the reading and count `loaded`.
5. Return `(readings, counts)`.

**Never catch `Exception` here.** A `TypeError` from a typo in your own code must crash, not become a "bad row".

### Part C: run it and read the quarantine (10 min, `run_loader.py` and Notes)

`run_loader.py` sets up logging with `basicConfig`, calls `load_readings`, and prints the counts and the mean temperature and humidity of the loaded readings.

**Reference (Python 3.14):** **loaded 1,805, quarantined 195, blank 9**, which with the header accounts for all 2,010 lines. The mean temperature is **19.01** °C and the mean humidity **55.36** %. You'll see 195 `WARNING` lines on the screen. Then:

1. **Reasons.** Count the quarantine file's rows by the field named at the start of each reason. Which field dominates?
2. **By sensor.** Count quarantined rows per `sensor_id` with a `Counter`. One sensor is far above the rest. Look at its timestamps in the quarantine file: when does its trouble start, and is it random or systematic? Then look at that sensor's *loaded* readings: what's its last timestamp? Explain in two sentences what a chart of that sensor drawn from your clean data would show, and why someone could misread it.
3. **What if you'd been lenient?** Suppose the loader had skipped the finiteness check. Run `statistics.fmean` on the temperatures with the 13 `nan` rows included. What do you get, and why does a single `nan` do that?
4. **`"18,0"`** is obviously 18.0 written with a European decimal comma. Argue for or against fixing it in the loader (with `.replace(",", ".")`) instead of quarantining it. What would you need to know about the data's source first?

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run python src/pyds/days/day13_exceptions/run_loader.py
```
All pass or run. Paste the output into Notes: the counts and means, not all 195 warnings. Make one commit for Day 13.

### Stretch

- **S1.** Add `finally:` to a small experiment and show when it runs (on success, on a caught error, on an uncaught error). Then explain why a `with` statement makes most `finally` blocks unnecessary.
- **S2.** Give `RowError` a `field` attribute, so the quarantine can have a separate `field` column instead of parsing the reason text. You'll need an `__init__`; Fluent Python ch. 11 shows the pattern. (This is a step into classes, so it's optional.)
- **S3.** Make `load_readings` raise `LoaderError` if more than 20% of rows are quarantined, after reading the whole file. Why might a pipeline *want* to die on too many bad rows?

---

## 3. Project references

- [Tutorial §8 Errors and Exceptions](https://docs.python.org/3/tutorial/errors.html): [handling](https://docs.python.org/3/tutorial/errors.html#handling-exceptions), [raising](https://docs.python.org/3/tutorial/errors.html#raising-exceptions), [chaining with `from`](https://docs.python.org/3/tutorial/errors.html#exception-chaining), [user-defined exceptions](https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions), [`finally`](https://docs.python.org/3/tutorial/errors.html#defining-clean-up-actions) (S1)
- Glossary: [EAFP](https://docs.python.org/3/glossary.html#term-EAFP), [LBYL](https://docs.python.org/3/glossary.html#term-LBYL)
- [Built-in exception hierarchy](https://docs.python.org/3/library/exceptions.html#exception-hierarchy); [`BaseException.__cause__`](https://docs.python.org/3/library/exceptions.html#BaseException.__cause__)
- [`csv.reader`](https://docs.python.org/3/library/csv.html#csv.reader), [`csv.writer`](https://docs.python.org/3/library/csv.html#csv.writer)
- [`logging` basic tutorial](https://docs.python.org/3/howto/logging.html#a-simple-example), [`logging.getLogger`](https://docs.python.org/3/library/logging.html#logging.getLogger), [`basicConfig`](https://docs.python.org/3/library/logging.html#logging.basicConfig)
- [`typing.NamedTuple`](https://docs.python.org/3/library/typing.html#typing.NamedTuple); [`collections.Counter`](https://docs.python.org/3/library/collections.html#collections.Counter)
- [`float`](https://docs.python.org/3/library/functions.html#float) (what it accepts); [`math.isfinite`](https://docs.python.org/3/library/math.html#math.isfinite); [`datetime.fromisoformat`](https://docs.python.org/3/library/datetime.html#datetime.datetime.fromisoformat)
- [Unpacking with `*`](https://docs.python.org/3/reference/expressions.html#expression-lists) (`[line_no, reason, *fields]`); [`next` with a default](https://docs.python.org/3/library/functions.html#next)
- pytest: [`pytest.raises` and `excinfo`](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions), [`tmp_path`](https://docs.pytest.org/en/stable/how-to/tmp_path.html)
- Effective Python (Slatkin), the items on `try`/`except`/`else`/`finally` and on defining a root exception for your API, if you have the book

## 4. Common failure to expect

**The over-wide `try`.** It's tempting to wrap the whole loop body, or the whole function, in `try: ... except Exception:`, so that "nothing crashes". Then a typo, such as `readings.apend(r)`, is logged as "bad row" 1,805 times, the output is an empty list, and the program reports success. Keep the `try` around the **one call** that's expected to fail, catch the **one exception type** it's documented to raise, and let everything else crash. Test 9 and the deliberate break in Part A are there to prove your loader does this.

## To submit

Say "Submit Day 13". Notes.md (in `days/day13_exceptions/`):
- minutes per part;
- Part 0 predictions vs actuals;
- the first `ImportError`;
- which test caught each deliberate break, or why none could;
- the Part C counts and means, and the four data-reasoning answers;
- the four command outputs;
- what broke;
- one doubt.
