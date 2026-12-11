# Math Course

## Week 1

### Day 1

# Import Statements
import math
from collections.abc import Callable

# Difference Quotient


def difference_quotient(f: Callable[[float], float], x: float, h: float) -> float:
    """Compute the difference quotient of f at x with increment h."""
    if h == 0:
        raise ValueError("h must be non-zero to compute the difference quotient.")
    return (f(x + h) - f(x)) / h


# Callable Functions


def square(x: float) -> float:
    """Return the square of x."""
    return x * x


def cube(x: float) -> float:
    """Return the cube of x."""
    return x * x * x


def area_of_circle(radius: float) -> float:
    """Return the area of a circle given its radius."""
    return math.pi * radius * radius


# Main Function


def main() -> None:

    r: float = 2.0
    exact_value_of_diff_quotient: float = (
        2 * math.pi * r
    )  # The derivative of area_of_circle at radius r
    h_equals_01: float = difference_quotient(area_of_circle, r, 0.1)
    h_equals_001: float = difference_quotient(area_of_circle, r, 0.01)
    h_equals_0001: float = difference_quotient(area_of_circle, r, 0.001)

    # Error calculations
    def error(h: float, diff_quot: float) -> float:
        return abs(diff_quot - exact_value_of_diff_quotient)

    print("Math Course - Week 1 - Day 1")
    print()
    print(
        f"{'Radius:':<15}{'Exact Value:':<20}{'h = 0.1':<20}{'Error:':<20}{'h = 0.01':<20}{'Error:':<20}{'h = 0.001':<20}{'Error:':<20}"
    )
    print(
        f"{r:<15}{exact_value_of_diff_quotient:<20}{difference_quotient(area_of_circle, r, 0.1):<20}{error(0.1, h_equals_01):<20}{difference_quotient(area_of_circle, r, 0.01):<20}{error(0.01, h_equals_001):<20}{difference_quotient(area_of_circle, r, 0.001):<20}{error(0.001, h_equals_0001):<20}"
    )
    print()
    print(
        "The error is approximately pi times the value of h, because the derivative of the area of a circle is 2 * pi * r, and the difference quotient approximates this value as h approaches 0."
    )


if __name__ == "__main__":
    main()
