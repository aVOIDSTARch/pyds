# Day 3: Tooling and the course repository

Expands the syllabus's Day 3 brief. Nothing here replaces it; anything beyond the brief is marked **Addition**.

**Goal:** a real Python project you'd be comfortable handing to a TA: a package, tests, a linter, a type checker, and git. From Day 4 on, every lesson lives in this repo, and "done" means these three commands pass.

**Honest time estimate:** reading ~35 min, project ~45 min. This is a setup day; it overruns the 30-minute timebox once, then saves you that time every day after.

---

## 1. Reading / tutorials (≈35 min)

Read in this order. Skim anything that's pure reference.

1. **uv, project layouts:** [Creating projects](https://docs.astral.sh/uv/concepts/projects/init/), especially *packaged applications* and *libraries* (that's where the `src/` layout comes from), and [Managing dependencies → development dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/) (what `--dev` means).
2. **pytest:** [Get started](https://docs.pytest.org/en/stable/getting-started.html) (10 min), then [Good integration practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html), just the section on the `src` layout and test discovery.
3. **ruff:** [Tutorial](https://docs.astral.sh/ruff/tutorial/) (10 min). It covers `ruff check`, `ruff format`, and configuring rules in `pyproject.toml`.
4. **mypy:** [Getting started](https://mypy.readthedocs.io/en/stable/getting_started.html), the first half, up to "Library stubs".
5. **git, if you haven't used it from the command line:** [Pro Git §2.1–2.2](https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository).

Java map, from the syllabus:

| Tool | Job | Java analogue |
| --- | --- | --- |
| ruff | Linter and formatter | Checkstyle + google-java-format |
| mypy (or Pyright in VS Code) | Static type checker | javac's type checking, opt-in |
| pytest | Tests | JUnit |
| hypothesis | Property-based tests | jqwik |
| ipykernel + Jupyter | Notebooks bound to this environment | JShell, with plots |
| VS Code + Python extension | Editor; select `.venv` as the interpreter | IntelliJ |

The key difference from Java: **none of these run unless you run them.** Python has no compiler step to catch type errors. mypy is the step you add yourself.

## 2. Setup

**Where the repo lives.** The syllabus calls it `pyds/`. You already have a `pyds` from Day 2 inside `days/day2_env_setup_part2/`; that was a throwaway. Pick **one** of these and stick with it:
- (a) make your existing `~/Documents/Python Course` folder the repository (it already has `days/` and `math/`), or
- (b) create a fresh `pyds/` and move `days/` and `math/` into it.

Either is fine; (a) is less moving. What matters is **one repo, one `pyproject.toml` at its root, one `.venv`**. The per-day `uv init` projects (Day 1's, Math Day 1's) each have their own `pyproject.toml` and `.venv`. After today, stop making those. Days are folders, not projects.

Then, at the repo root:
1. `uv init --lib` (or `--package`) if there's no root `pyproject.toml` yet. Read what it generated.
2. `uv add --dev ruff mypy pytest hypothesis ipykernel`
3. **Addition:** before pressing enter, look up each of the five on pypi.org and note the maintainer and monthly downloads in Notes.md, one line each. This is the habit that would have stopped `uv add any` on Day 1.

## 3. Project (≈45 min)

**Required (from the syllabus):**
1. Package at `src/pyds/` containing `stats.py` with **one function**: `mean(xs: list[float]) -> float`.
2. `tests/test_stats.py` with at least one passing test.
3. ruff and mypy settings in `pyproject.toml` (`[tool.ruff]`, `[tool.mypy]`). At minimum: mypy `strict = true`, and ruff's default rules plus `I` (import sorting).
4. A `days/` folder (you have one).
5. A `.gitignore` that excludes `.venv/` (and `__pycache__/`).
6. `git init` and a first commit.

**Done means:** from a fresh clone (`git clone <repo> /tmp/check && cd /tmp/check && uv sync`), all three pass:
```
uv run ruff check
uv run mypy src
uv run pytest
```
Paste the output of all three, run *in the clone*, into Notes.md. The fresh clone is the point: it proves the repo is complete and doesn't depend on files that exist only on your disk.

**Design questions you must answer in code (pick a behaviour and test it):**
- What does `mean([])` do? Return `0.0`? `nan`? Raise? Pick one, justify it in the docstring, and **write a test for it**. (Hint: what does the standard library's `statistics.mean([])` do?)
- Your test for `mean([0.1, 0.2])` may fail with `==`. Find out why, and fix it the pytest way.

**Stretch:**
- A hypothesis property test: for any non-empty list of finite floats, `min(xs) <= mean(xs) <= max(xs)`. Run it and see whether hypothesis finds a counterexample. If it does, that is a real lesson about floats, not a bug in hypothesis.
- In VS Code, select `.venv` as the interpreter and confirm the editor's mypy/Pylance agrees with the terminal.

## 4. Project references
- uv: [init / project layouts](https://docs.astral.sh/uv/concepts/projects/init/), [dev dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/)
- ruff: [configuration in pyproject.toml](https://docs.astral.sh/ruff/configuration/)
- mypy: [config in pyproject.toml](https://mypy.readthedocs.io/en/stable/config_file.html) (look for "Using a pyproject.toml file" and `strict`)
- pytest: [assertions, including `pytest.raises`](https://docs.pytest.org/en/stable/how-to/assert.html); [`pytest.approx`](https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx)
- Exceptions: [raising exceptions](https://docs.python.org/3/tutorial/errors.html#raising-exceptions)
- [`statistics.mean`](https://docs.python.org/3/library/statistics.html#statistics.mean), to compare behaviour, not to call it
- hypothesis: [quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html); `floats(allow_nan=False, allow_infinity=False)` is the strategy you'll want
- git: [`.gitignore` syntax](https://git-scm.com/docs/gitignore)
- VS Code: [Python environments](https://code.visualstudio.com/docs/python/environments)

## 5. Common failure to expect
VS Code or Jupyter silently using a different interpreter than `.venv`. If an import works in the terminal and fails in the editor, that is the cause nine times out of ten. Your Day 1 report is the tool for diagnosing it: run it from both places and compare `sys.executable`.

## To submit
Say "Submit Day 3". Notes.md: minutes, the three command outputs from the fresh clone, your `mean([])` decision in one sentence, what broke, one doubt.
