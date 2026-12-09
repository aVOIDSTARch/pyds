# Math track, Day 1: The derivative as a rate

Week 1 of the Math track: functions, limits, the derivative as a rate. Source: 3Blue1Brown, *Essence of Calculus*.
Per the syllabus: watch one unit, work 3 to 5 problems by hand, then check one of them numerically in Python.
Daily math work is self-checked. The Friday problem set is the graded one.

**Honest time estimate:** about 35 minutes today, not 20. The video alone runs about 17 minutes. Later days use shorter units.

---

## 1. Watch (17 min)

[Essence of Calculus, Chapter 1: "The essence of calculus"](https://www.3blue1brown.com/lessons/essence-of-calculus)

Watch for one idea: you cut a circle into thin rings and add up their areas. Every thin ring of radius r and width dr has area about 2πr·dr. Adding the rings up gives πR². That one picture contains both halves of calculus:
- **Derivative:** how much the area grows per unit of radius. The answer is 2πr, the circumference.
- **Integral:** adding up many thin pieces. The answer is the area under the graph of 2πr, from 0 to R.

## 2. Worked example (read it, do not skip it)

Let A(r) = πr². What is the rate of change of area with respect to radius at r?

Grow the radius by a small amount h and see how much area you gain:

    A(r + h) − A(r) = π(r + h)² − πr²
                    = π(r² + 2rh + h²) − πr²
                    = π(2rh + h²)

Divide by h to get the *average* rate of change over that step:

    [A(r + h) − A(r)] / h = 2πr + πh

Now shrink h toward 0. The term πh disappears, and what remains is the *instantaneous* rate:

    dA/dr = lim (h → 0) of (2πr + πh) = 2πr

Read it geometrically: the extra area is a thin ring (2πr·h) plus a sliver so small (πh²) that it vanishes faster than h does. Calculus is the habit of ignoring the parts that shrink faster than the step.

The expression [f(x + h) − f(x)] / h is the **difference quotient**. Today you use it by hand and in code.

## 3. Problems by hand (12 min)

Pen and paper. Show the algebra, as in the worked example.

1. **Square.** A square has side s, so A(s) = s². Use the difference quotient to find dA/ds. Then draw the square growing by h on two sides. Which piece of the drawing is the h² term, and why can you drop it?
2. **Sphere.** V(r) = (4/3)πr³. Find dV/dr with the difference quotient. Hint: expand (r + h)³. Which familiar formula comes out, and what does that say about how a sphere's volume grows?
3. **Area under a line.** Using only geometry (no calculus), find the area under f(x) = 2x from x = 0 to x = 3. Compare your answer with g(x) = x² at x = 3. Do the same from 0 to 5. State the pattern in one sentence. You'll formalize it in Week 3.
4. **A rate with units (data center).** A GPU cluster's cumulative energy use is E(t) = 5t² kWh, where t is hours since a training job started.
   a. What is the average power (kWh per hour) between t = 2 and t = 2.1?
   b. What is the instantaneous power at t = 2? Use the difference quotient and take h → 0.
   c. In one sentence: why is (a) slightly larger than (b)?

## 4. Numerical check in Python (8 min)

Create `math/day01_derivative.py` in your course folder. No AI autocomplete.

**Required:**
1. Write a function `difference_quotient(f, x, h)` that returns [f(x + h) − f(x)] / h. Here `f` is any one-argument function, which means you pass a function as an argument.
2. Define `area(r)` = πr² using `math.pi`.
3. For r = 2 and h in [0.1, 0.01, 0.001], print a small aligned table with columns h, approximation, exact value (2π·2) and absolute error.
4. Confirm that the error shrinks roughly in proportion to h. Using the worked example, explain in one comment line why the error is close to π·h.

**Addition (optional, not in the syllabus brief):** check the video's ring argument. For R = 3 and n in [10, 100, 1000] rings, sum 2π·rᵢ·Δr, where Δr = R/n and rᵢ is the inner radius of ring i, then compare with π·3². Does the sum come out too small or too large, and why?

**Project references** (everything the code needs):
- [Defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions) and [lambda expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions). Passing `area`, or `lambda r: ...`, as an argument works because functions are ordinary objects in Python. In Java terms, it's like passing a `DoubleUnaryOperator`, without needing the interface.
- [`math.pi`](https://docs.python.org/3/library/math.html#math.pi)
- [Format spec mini-language](https://docs.python.org/3/library/string.html#format-specification-mini-language), for width, alignment and scientific notation such as `.3e`.
- Type hints: a function argument can be annotated `Callable[[float], float]` ([collections.abc.Callable](https://docs.python.org/3/library/collections.abc.html#collections.abc.Callable)).

Note: what happens when h gets *very* small, such as 1e-12, is Friday's problem set. Don't go there today.

---

## Answers (check only after attempting)

<details><summary>Show answers</summary>

1. (s + h)² − s² = 2sh + h², divide by h → 2s + h → **2s**. Two strips of size s × h, plus an h × h corner. The corner is second-order small, so it drops out.
2. (r + h)³ = r³ + 3r²h + 3rh² + h³. The difference quotient is (4/3)π(3r² + 3rh + h²), which tends to **4πr²**, the surface area. A sphere's volume grows by one thin shell of its surface per unit of radius, which is the ring argument one dimension up.
3. The triangle with base 3 and height 6 has area **9 = 3²**. From 0 to 5 the area is **25 = 5²**. The area under 2x from 0 to a equals a², and 2x is the derivative of x². That is the fundamental theorem of calculus in miniature.
4. a. [5(2.1)² − 5(2)²] / 0.1 = (22.05 − 20) / 0.1 = **20.5 kWh/h**. b. dE/dt = 10t, which gives **20 kWh/h** at t = 2. c. Power is rising over the interval, so the average over [2, 2.1] includes later, higher rates. The leftover 0.5 is the 5h term with h = 0.1.
Python: the absolute error should come out about 0.314, 0.0314 and 0.00314. Error ≈ πh, because the exact difference quotient is 2πr + πh.

</details>
