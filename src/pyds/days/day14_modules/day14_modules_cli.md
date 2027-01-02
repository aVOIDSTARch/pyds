# Day 14: Modules, packages, imports, `__main__`, `argparse`

Expands the syllabus's Day 14 brief: *turn `pyds.stats` into a CLI: `uv run pyds-stats data.csv --column price`.* Your stats module lives at `pyds.math.stats`; that's the one we'll use. Nothing here replaces the brief; anything beyond it is marked **Addition**.

**Goal:** turn code you already have into a **command** that anyone can run from a terminal, with proper options, help text, error messages and exit codes. Along the way, you'll finally see what `import` actually does. That explains the Day 10 bug, where module-level counts leaked between tests.

## What's new today (and what isn't)

- **One new design idea:** a **thin command-line layer over a library.** The statistics stay in `pyds.math.stats`, untouched. A new module, `pyds/cli.py`, only reads arguments, calls the library and prints. Its `main(argv)` takes the argument list as a **parameter**, so tests can call it like any other function.
- **New syntax, each shown on its own in §1.4:** `argparse` (a parser, positional and optional arguments, `parse_args`); printing to `sys.stderr`; returning an exit code; and one `[project.scripts]` line in `pyproject.toml`.
- **Reused, nothing new:** your Day 5 `mean`, `median` and `stdev` (unchanged); reading CSV (Days 10 and 13) with `csv.DictReader`, which reads each row as a dict; EAFP with `float` and `math.isfinite` (Day 13); `str.partition` (Day 7); `tmp_path` tests; `pytest.raises`; `if __name__ == "__main__":` (Day 1).
- **Independent of Days 10–13.** The only earlier code it uses is Day 5's stats module, whose tests already pass.

**A note on placeholders:** in this spec, anything in `<angle brackets>` is a placeholder for you to replace. It's never literal Python. Anything else in a code block is real code.

**Honest time estimate:** reading ~30 min, and a nominal 45-min project. At your recent pace, plan on **75–90 min**. The code goes in `src/pyds/cli.py`. That's a real module of the package, not a `days/` file, because commands must live in the package. Tests go in `tests/test_cli.py`, Notes in `src/pyds/days/day14_modules/Notes.md` (your usual day folder).

**Standing rule:** before asking for any review, paste your ruff, mypy and pytest output and say in one line what you expected.

---

## 1. Concepts and building blocks

### 1.1 Script, module, package

- A **module** is one `.py` file. `pyds/cli.py` is the module `pyds.cli`.
- A **package** is a folder of modules, marked by an `__init__.py` file. `src/pyds/` is the package `pyds`, and `src/pyds/math/` is the subpackage `pyds.math`. Dots in an import name mean folders.
- A **script** is a module you *run*, rather than import. The same file can be both, and `__name__` tells it which role it's playing (§1.3).

Your repo uses the **src layout**: the package lives under `src/`, and `uv sync` installs it in editable mode. That's the `.pth` file from the Day 4 import saga. So `import pyds...` works from anywhere, as long as you run through `uv run`.

### 1.2 What `import` actually does

The first time Python executes `import pyds.math.stats`, it:
1. finds the file by searching `sys.path`;
2. **runs the whole file, top to bottom**, creating every function, class and module-level variable;
3. stores the resulting module object in the `sys.modules` dictionary.

**Every later import of the same name just returns the stored object. The file is not run again.** That's the real explanation of the Day 10 leak: pytest imported `convert.py` once, so its module-level `accumulated_results` was created once and shared by every test in the run. It's also why code at module level should only *define* things (functions, constants), never *do* things such as reading files or printing.

### 1.3 `__name__` and `python -m`

Every module has a variable `__name__`. When the file is **imported**, it's the module's dotted name (`"pyds.cli"`). When the file is **run directly**, it's the string `"__main__"`. So
```python
if __name__ == "__main__":
    <code that should only run when executed as a script>
```
keeps that code from running on import. `python -m pyds.cli` runs a module **by its import name** rather than its file path, which is how you run a file that lives inside a package.

### 1.4 The building blocks, each on its own

**A. `argparse`: declare the arguments and let it parse.**
```python
import argparse

parser = argparse.ArgumentParser(prog="greet", description="Say hello.")
parser.add_argument("name")                                   # positional: required, by position
parser.add_argument("--times", type=int, default=1)           # optional: --times 3
parser.add_argument("--shout", action="store_true")           # a flag: present = True
args = parser.parse_args(["Ada", "--times", "2"])             # a list of strings, as typed
args.name, args.times, args.shout                             # ('Ada', 2, False)
```
- `type=int` converts the text and gives a clean error for `--times abc`.
- `required=True` makes an `--option` mandatory; `choices=[0, 1]` restricts its values.
- You get `--help` for free, built from your `help="..."` strings.
- **On bad input, `parse_args` prints a usage message and raises `SystemExit(2)`.** It doesn't return. That's the Unix convention: exit code 2 means "you called me wrong".
- `parse_args(None)` (or no argument) reads the real command line, `sys.argv[1:]`. Passing a list is how tests supply arguments.

**B. stdout, stderr and exit codes.** Results go to standard output (`print(...)`). Error messages go to standard error (`print("...", file=sys.stderr)`), so they don't end up in a file when someone writes `pyds-stats data.csv --column price > out.txt`. A command reports success or failure through its **exit code**: 0 is success; anything else is a failure, with 1 for "ran, but couldn't do the job" and 2 for "called wrong". The shell shows the last one with `echo $?`.

**C. The `main(argv) -> int` pattern.**
```python
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    <do the work; print results; return 0, or print an error to stderr and return 1>

if __name__ == "__main__":
    sys.exit(main())
```
`main` **returns** the exit code rather than calling `sys.exit` itself, so a test can call `main([...])` and check the number. Only the script entry point turns it into a real exit.

**D. Making it a command: `[project.scripts]`.** In `pyproject.toml`:
```toml
[project.scripts]
pyds-stats = "pyds.cli:main"
```
This means: create a command called `pyds-stats` that calls the function `main` in the module `pyds.cli`, and exits with whatever it returns. After editing `pyproject.toml`, run **`uv sync`** to install the command into `.venv/bin/`. Then `uv run pyds-stats ...` works.

**E. Testing output: pytest's `capsys` fixture.** It captures everything printed during the test:
```python
def test_example(capsys: pytest.CaptureFixture[str]) -> None:
    print("hello")
    print("oops", file=sys.stderr)
    captured = capsys.readouterr()
    assert captured.out == "hello\n"
    assert "oops" in captured.err
```

---

## 2. Project

### Setup

Copy [prices.csv](/mnt/project-files/lessons/day14/prices.csv) into `src/pyds/days/day14_modules/data/` (keep it out of git; check `git status` after copying, since your `.gitignore` pattern `days/*/data/` may not match this path). It has 500 rows of daily prices for **two** tickers, `AAA` and `BBB`, with columns `date,ticker,price,volume`. A few `price` cells are empty or `n/a`.

### What the command does

```
uv run pyds-stats <csv-path> --column <name> [--where <COL>=<VALUE>] [--ddof {0,1}]
```
- It reads the CSV, takes the named column and converts each value with `float`. Values that don't parse, or aren't finite, are **skipped and counted**, not fatal.
- `--where ticker=AAA` keeps only rows whose `ticker` column equals `AAA`.
- `--ddof` defaults to 1 (the sample standard deviation, Day 5).
- It prints, one per line: `column`, `count`, `skipped`, then `mean`, `median`, `stdev`, `min` and `max`, each to 4 decimal places.

**Exit codes:**
- **0** when it succeeds;
- **1** when the file doesn't exist, a named column doesn't exist, or there are too few numeric values (`count <= ddof`), with a one-line message on stderr starting `pyds-stats:`;
- **2** for bad usage. That's argparse's own, plus a `--where` without an `=`.

### Skeleton (signatures only; the bodies are yours)

Here the `...` **is** real Python: it's the `Ellipsis` literal, a valid placeholder body that makes the file import. Replace each one with your code. (This is the one place in the spec where `...` is literal.)

```python
# src/pyds/cli.py
"""Command-line interface: summary statistics for one CSV column."""

def build_parser() -> argparse.ArgumentParser: ...
def read_column(path: Path, column: str,
                where: tuple[str, str] | None) -> tuple[list[float], int]: ...   # (values, skipped)
def main(argv: list[str] | None = None) -> int: ...

if __name__ == "__main__":
    sys.exit(main())
```

### Part 0: predict, then run (**Addition**, 5 min, Notes only)

Make a scratch file `src/pyds/days/day14_modules/who.py` containing `print("who.py ran, __name__ =", __name__)`. Then predict, and run from the repo root:
```
uv run python src/pyds/days/day14_modules/who.py
uv run python -c "import pyds.days.day14_modules.who"
uv run python -c "import pyds.days.day14_modules.who; import pyds.days.day14_modules.who"
uv run python -m pyds.days.day14_modules.who
uv run python -c "import sys; print(sys.argv)" a b --c
uv run python -c "import sys; import pyds.math.stats; print('pyds.math.stats' in sys.modules)"
```
Explain each in one sentence. **The third line is the key one:** how many times does the message print, and what does that say about Day 10's global counts?

### Part A: tests first (10 min)

`tests/test_cli.py` starts with `from pyds.cli import main`. Run pytest and see the `ImportError`. Each test writes a tiny CSV with `tmp_path` and calls `main([...])` with a list of strings, exactly as a user would type them. Use a file like this one:
```
ticker,price
A,1
A,2
B,n/a
B,3
```
1. **Success:** `main([<path as str>, "--column", "price"])` returns `0`, and the captured stdout contains `count    3`, `skipped  1` and `mean     2.0000`. The spacing must match the output format you choose; decide it once.
2. **`--where`:** with `"--where", "ticker=A"`, the mean is `1.5000`.
3. **Missing column:** `--column nope` returns `1`, and stderr mentions `nope`.
4. **Missing file:** a path that doesn't exist returns `1`. The test must not crash with a traceback.
5. **Bad usage:** `main([])` raises `SystemExit` with code `2`. Use `pytest.raises(SystemExit) as info`, then `info.value.code`.
6. **`--ddof 0` versus the default:** on `[1, 2, 3]`, the sample stdev is 1.0 and the population stdev is about 0.8165. Both numbers must appear in the right run.

**Prove it can fail:** once green, change the missing-column branch in `main` to `return 0`, and note which tests go red. Then delete `file=sys.stderr` from that branch's `print` and note which ones go red. Undo both.

### Part B: the code (20 min)

**B1. `build_parser()`:** one positional `path` (`type=Path`), `--column` (`required=True`), `--where` (with `metavar="COL=VALUE"` so the help text reads well) and `--ddof` (`type=int`, `choices=[0, 1]`, `default=1`). Give each a `help=` string. Return the parser. Nothing else happens here, which is why it's a separate function: tests and `--help` both use it.

**B2. `read_column(path, column, where)`:**
1. Open the file (`encoding="utf-8"`, `newline=""`) and make a `csv.DictReader`. Its `fieldnames` attribute is the header list.
2. If `column` isn't in `fieldnames`, raise `KeyError(column)`. Do the same for the `where` column if one is given.
3. For each row: if `where` is given and `row[<where column>]` doesn't equal `<where value>`, `continue`. Otherwise `float(row[column])` inside `try`/`except ValueError` (Day 13's EAFP). Keep finite values, and count everything else as skipped.
4. Return `(values, skipped)`.

It never prints; it only returns or raises. That's the library-versus-CLI split from "What's new".

**Hand trace** of `read_column(path, "price", ("ticker", "A"))` on the Part A file:

| row | `row["ticker"]` | kept by `where`? | `float(row["price"])` | values | skipped |
| --- | --- | --- | --- | --- | --- |
| 1 | `A` | yes | 1.0 | [1.0] | 0 |
| 2 | `A` | yes | 2.0 | [1.0, 2.0] | 0 |
| 3 | `B` | no, `continue` | (not tried) | [1.0, 2.0] | 0 |
| 4 | `B` | no, `continue` | (not tried) | [1.0, 2.0] | 0 |

It returns `([1.0, 2.0], 0)`. Notice that the `n/a` row is *filtered out* before parsing, so it doesn't count as skipped. Without `--where`, the same file gives `([1.0, 2.0, 3.0], 1)`.

**B3. `main(argv)`:**
1. `args = build_parser().parse_args(argv)`.
2. If `args.where` was given, split it with `str.partition("=")`. If there's no `=`, print an error to stderr and `return 2`.
3. Call `read_column` in a `try`. Catch **`FileNotFoundError`** and **`KeyError`** separately, print a `pyds-stats: ...` message to stderr for each, and `return 1`. This is the one place it's right to turn exceptions into messages: at the outer edge of the program, where a human reads them.
4. If `len(values) <= args.ddof`, print an error and `return 1` (Day 5's rule for `variance`).
5. Print the eight lines using your own `mean`, `median` and `stdev` from `pyds.math.stats`, plus the built-in `min` and `max`, each with `:.4f` (Day 8's format spec). `return 0`.

**B4. Register the command:** add the `[project.scripts]` section (§1.4 D) to `pyproject.toml`, run `uv sync`, then run `uv run pyds-stats --help`.

### Part C: run it on real data (10 min, Notes)

```
uv run pyds-stats src/pyds/days/day14_modules/data/prices.csv --column price
uv run pyds-stats src/pyds/days/day14_modules/data/prices.csv --column price --where ticker=AAA
uv run pyds-stats src/pyds/days/day14_modules/data/prices.csv --column price --where ticker=BBB
uv run pyds-stats src/pyds/days/day14_modules/data/prices.csv --column ticker;  echo "exit code: $?"
uv run pyds-stats src/pyds/days/day14_modules/data/prices.csv;                  echo "exit code: $?"
```
**Reference (Python 3.14):**

| run | count | skipped | mean | stdev |
| --- | --- | --- | --- | --- |
| all rows | 489 | 11 | 69.9507 | 18.6282 |
| `ticker=AAA` | 246 | 4 | 87.1409 | 8.7795 |
| `ticker=BBB` | 243 | 7 | 52.5482 | 4.1518 |

`--column ticker` exits with **1** (no numeric values), and the last command exits with **2** (missing `--column`).

**Data reasoning (Notes):**
1. The all-rows mean, 69.95, matches **neither** stock. What is it actually the mean of, and why is its stdev (18.6) so much larger than either stock's own? This is the "hidden grouping" problem. Name one real dataset where mixing groups like this would mislead someone.
2. `skipped` differs between the two tickers (4 against 7). Would you trust a comparison of the two means more or less if one ticker had 50% missing prices? What would you check?
3. Run AAA with `--ddof 0` and compare the stdev with the default. Why is the difference so small here, and when would it matter (Day 5)?

### Done means

```
uv run ruff check
uv run mypy src tests
uv run pytest
uv run pyds-stats --help
```
All pass or run. Paste the output and the Part C runs into Notes. Make one commit for Day 14. Also check with `git diff pyproject.toml` that only the `[project.scripts]` lines changed.

### Stretch

- **S1.** Add `--format {text,json}`. The JSON output is one object with the eight fields, written with `json.dumps` (Day 10). Why is JSON output useful for a command that other programs might call?
- **S2.** Add `src/pyds/__main__.py` so that `uv run python -m pyds --column price <csv-path>` works too. What does a package's `__main__.py` do?
- **S3.** Make `--where` repeatable (`action="append"`), so that `--where ticker=AAA --where date=2026-06-01` keeps rows matching **all** conditions.

---

## 3. Project references

- [Tutorial §6 Modules](https://docs.python.org/3/tutorial/modules.html): [executing modules as scripts](https://docs.python.org/3/tutorial/modules.html#executing-modules-as-scripts), [the module search path](https://docs.python.org/3/tutorial/modules.html#the-module-search-path), [packages](https://docs.python.org/3/tutorial/modules.html#packages)
- [`__main__`: top-level code environment](https://docs.python.org/3/library/__main__.html); [`python -m`](https://docs.python.org/3/using/cmdline.html#cmdoption-m); [`sys.modules`](https://docs.python.org/3/library/sys.html#sys.modules), [`sys.argv`](https://docs.python.org/3/library/sys.html#sys.argv), [`sys.stderr`](https://docs.python.org/3/library/sys.html#sys.stderr), [`sys.exit`](https://docs.python.org/3/library/sys.html#sys.exit)
- [`argparse` tutorial](https://docs.python.org/3/howto/argparse.html) (read this first) and [reference](https://docs.python.org/3/library/argparse.html): [`add_argument`](https://docs.python.org/3/library/argparse.html#the-add-argument-method) (`type`, `required`, `choices`, `default`, `help`, `metavar`), [`parse_args`](https://docs.python.org/3/library/argparse.html#the-parse-args-method)
- [`csv.DictReader`](https://docs.python.org/3/library/csv.html#csv.DictReader) and its [`fieldnames`](https://docs.python.org/3/library/csv.html#csv.csvreader.fieldnames)
- [`str.partition`](https://docs.python.org/3/library/stdtypes.html#str.partition); [format spec `.4f`](https://docs.python.org/3/library/string.html#format-specification-mini-language)
- Entry points: [uv: command-line entry points](https://docs.astral.sh/uv/concepts/projects/config/#entry-points); [`[project.scripts]` spec](https://packaging.python.org/en/latest/specifications/pyproject-toml/#entry-points)
- pytest: [`capsys`](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html), [`pytest.raises`](https://docs.pytest.org/en/stable/how-to/assert.html#assertions-about-expected-exceptions), [`tmp_path`](https://docs.pytest.org/en/stable/how-to/tmp_path.html)
- Your own [`pyds.math.stats`](/Users/louisc/_code/pyds/src/pyds/math/stats.py) from Day 5: `mean`, `median`, `stdev(xs, *, ddof=1)`

## 4. Common failure to expect

**"`pyds-stats`: command not found" or "Failed to spawn".** Adding `[project.scripts]` changes nothing until **`uv sync`** installs the command. The same goes for a moved or stale `.venv`, as after your 2026-12-31 folder rename. The fix is always `uv sync` (or `rm -rf .venv && uv sync`).

The second most common: **calling `sys.exit` inside `main`**, or letting `main` print and return nothing. Then a test that calls `main([...])` either stops the test run or can't check the outcome. Return the code; only the entry point exits.

## To submit

Say "Submit Day 14". Notes.md (in `src/pyds/days/day14_modules/`):
- minutes per part;
- Part 0 predictions vs actuals, and the Day 10 explanation;
- the first `ImportError`;
- which tests caught the deliberate break;
- the Part C outputs with exit codes, and the three data-reasoning answers;
- the four command outputs;
- what broke;
- one doubt.
