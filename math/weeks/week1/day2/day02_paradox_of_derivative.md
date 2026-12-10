# Math track, Day 2: The paradox of the derivative

Week 1 of the Math track: functions, limits, the derivative as a rate. Source: 3Blue1Brown, *Essence of Calculus*.
Per the syllabus: watch one unit, work 3 to 5 problems by hand, then check one of them numerically in Python.
Daily math work is self-checked. The Friday problem set is the graded one.

**Honest time estimate:** about 35 minutes again, not 20, because the video runs about 17 minutes.

**Carried over from Day 1's review:** a "because" must predict the specific number, not just the direction. Today the code makes you write the prediction down *before* you run it.

---

## 1. Watch (17 min)

[Essence of Calculus, Chapter 2: "The paradox of the derivative"](https://www.3blue1brown.com/lessons/derivatives)

Day 1 gave you the derivative as "how fast the area grows". Today's video fixes what that phrase actually means, because "instantaneous rate of change" is a contradiction: change needs two moments, and an instant has one. Watch for three claims:
- **The derivative is not the ratio for any particular dt.** It is the value the ratio ds/dt *approaches* as dt shrinks.
- **You never set dt = 0.** You simplify with a small, finite dt first, and only then ask what happens as dt → 0. (Setting dt = 0 first gives 0/0.)
- **Read the derivative as the best constant approximation of the rate near a point.** Geometrically, that is the slope of the tangent line.

## 2. Worked example: the tangent line is the best *linear* approximation

Day 1 showed that the difference quotient is the derivative plus a leftover term. Today, look at the same leftover from the graph's side.

Take f(x) = x² at a = 3. The derivative is 2a = 6, so the tangent line through (3, 9) is

    T(x) = f(3) + 6·(x − 3) = 6x − 9

Step to x = 3 + h and compare the curve with the line:

    f(3 + h) − T(3 + h) = (9 + 6h + h²) − (9 + 6h) = h²

The gap is **exactly h²**, not "about" h². Two consequences:
- Halve h and the gap drops by a factor of 4, not 2. The tangent line hugs the curve *faster than* the step shrinks. That is what "best" linear approximation means: any other line through (3, 9) has a gap proportional to h.
- Divide the gap by h and you get h, which is Day 1's leftover term (πh there, h here). It's the same fact from a different angle.

This is the picture behind every gradient step in machine learning. "Move a little in the direction of the slope" works because, near the point, the function *is* its tangent line up to an h² error.

## 3. Problems by hand (12 min)

Pen and paper. Show the algebra.

1. **Velocity from position.** A delivery robot's position is s(t) = 4t² + t meters, with t in seconds.
   a. Write the average velocity over [3, 3 + h] and simplify it to the form *constant + something·h*.
   b. Predict the exact average velocity over [3, 3.1] from your formula, before computing s(3.1).
   c. What is the velocity at t = 3? Which part of the video justifies dropping the h term?
2. **Tangent line.** For f(x) = x³ at a = 1: the derivative there is 3 (from the video, 3t²). Write the tangent line T(x). Expand f(1 + h) − T(1 + h). Is the gap exactly h²? If not, what is it, and what does it shrink like?
3. **The paradox at zero.** For the video's s(t) = t³, the derivative at t = 0 is 0. But the car has moved 0.001 m by t = 0.1.
   a. Compute the average speed over [0, h] as a formula in h, then for h = 0.1 and h = 0.01.
   b. In one or two sentences: why are "velocity 0 at t = 0" and "the car has moved by t = 0.1" not a contradiction? Use the words *limit* or *best constant approximation*.
4. **A function with no derivative at a point (ReLU).** The activation function in most neural networks is ReLU(x) = max(0, x).
   a. Compute the difference quotient at x = 0 for a small positive h, then for a small negative h (that is, approaching from the left).
   b. Does ReLU have a derivative at 0? Explain using the definition: what must be true of the quotient as h → 0?
   c. Training needs *some* value at exactly x = 0. Frameworks just pick one by convention (commonly 0). In one sentence, why is that harmless in practice?

## 4. Numerical check in Python (10 min)

Create `math/day02_tangent.py` in your course repo. No AI autocomplete.

**Required:**

1. **Reuse, don't copy.** Import `difference_quotient` from your Day 1 file instead of pasting it. Run the Day 2 script and look at the output. If Day 1's table also prints, your Day 1 file has top-level code that runs on import. Fix it with the `if __name__ == "__main__":` guard from coding Day 1.
2. **Prediction first.** At the top of the file, write a comment predicting the exact value of the `error / h²` column for problem §2 (f(x) = x² at a = 3), with a one-line reason that predicts the number (per the carried-over habit).
3. **The table.** For h in `[0.1, 0.01, 0.001]`, print one row per h, built in a `for` loop over that list (Day 1 review: no hand-written cells per value). The columns are h, f(a + h), T(a + h), error, and error / h². Format h and error with `.3e`. Align the columns.
4. **ReLU.** For the same h values, print the right-hand quotient `difference_quotient(relu, 0.0, h)` and the left-hand quotient `difference_quotient(relu, 0.0, -h)`, one row per h.
5. **Compare with your prediction.** Add one comment line: did the output match the prediction exactly? If the last row is off in the 10th decimal place, say so. Don't explain it yet; that's Friday.

**Addition (optional, not in the syllabus brief):** the video builds a velocity curve "on a computer" from sampled positions. Sample s(t) = t³ at t = 0, 0.5, 1.0, …, 3.0. For each consecutive pair, compute the average velocity, and print it beside the exact derivative 3t² at the *left* end of the interval. Are the estimates consistently high or low? Predict the direction from the shape of t³ before you run it.

**Project references** (everything the code needs):
- [Modules and `import`](https://docs.python.org/3/tutorial/modules.html), especially §6.1.1 "Executing modules as scripts", which covers the `__name__ == "__main__"` guard.
- [`for` statements](https://docs.python.org/3/tutorial/controlflow.html#for-statements) and [`range`](https://docs.python.org/3/library/stdtypes.html#range) (for the Addition's time steps).
- [`max`](https://docs.python.org/3/library/functions.html#max), for ReLU.
- [Format spec mini-language](https://docs.python.org/3/library/string.html#format-specification-mini-language): width, `>` alignment, `.3e`, `.10f`.
- [`collections.abc.Callable`](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable), if you annotate `relu` or a function-typed parameter.

Note: the Friday problem set is about what happens when h gets very small. Keep to the three h values today.

---

## Answers (check only after attempting)

<details><summary>Show answers</summary>

1. a. [4(3 + h)² + (3 + h) − (36 + 3)] / h = (24h + 4h² + h) / h = **25 + 4h**. b. h = 0.1 gives **25.4 m/s**. Check: s(3.1) = 38.44 + 3.1 = 41.54 and s(3) = 39, so 2.54 / 0.1 = 25.4. c. **25 m/s.** The derivative is what the ratio approaches as h → 0, after you've simplified with a finite h. You never plug in h = 0 directly.
2. T(x) = 1 + 3(x − 1). f(1 + h) − T(1 + h) = (1 + 3h + 3h² + h³) − (1 + 3h) = **3h² + h³**. That's not exactly h², but it is dominated by 3h², so it still shrinks like h²: halve h and the gap drops by about 4×.
3. a. (h³ − 0) / h = **h²**: 0.01 m/s for h = 0.1, 0.0001 m/s for h = 0.01. b. Every interval [0, h] has a positive average speed, but those averages *approach* 0. The derivative is that limit: near t = 0, the best constant approximation of the speed is 0. "Moving at an instant" has no meaning; moving over an interval does.
4. a. h > 0: (h − 0) / h = **1**. h < 0: (0 − 0) / h = **0**. b. **No.** The quotient must approach a single value from both sides; it approaches 1 from the right and 0 from the left. c. A float input landing on exactly 0.0 is uncommon, and whichever value is picked is a valid slope "between" 0 and 1 (a subgradient), so optimization still works.

Python: error/h² prints 1.0000000000, 1.0000000000 and then about 0.9999999993 at h = 0.001. The exact value is 1, because the gap is exactly h²; the drift in the last row is floating-point cancellation (Friday's topic). The ReLU rows print 1.0 and **-0.0**. The minus sign is 0.0 / −h: IEEE 754 floats have a signed zero, and it compares equal to 0.0. (Coding Day 4 territory.)
Addition: forward averages run **high**, because 3t² increases, so every interval's average includes faster speeds than the left endpoint's.

</details>
