# Day 4

## Floats

from decimal import Decimal
from math import fsum

## Naive Sum


def naive_sum(xs: list[float]) -> float:
    """Compute the sum of a list of float numbers using a naive approach.

    Args:
        numbers: A list of float numbers.

    Returns:
        The sum of the numbers in the list.
    """
    total = 0.0
    for number in xs:
        total += number
    return total


### Part B1: Accumulation


def test_accumulation():
    """Test the accumulation of floating-point numbers."""
    xs = [0.1] * 10
    expected_sum = 1.0
    assert naive_sum(xs) == expected_sum
    assert sum(xs) == expected_sum  # Using built-in sum for comparison
    assert fsum(xs) == expected_sum  # Using math.fsum for comparison


### Part B2: Cancellation


def test_cancellation():
    """Test the cancellation of floating-point numbers."""
    CANCEL = [1e16, 0.1, 0.2, 0.3, -1e16]
    expected_sum = 1.0
    assert naive_sum(CANCEL) == expected_sum
    assert sum(CANCEL) == expected_sum  # Using built-in sum for comparison
    assert fsum(CANCEL) == expected_sum  # Using math.fsum for comparison


### Part B3: Representation


def test_representation():
    """Test the representation of floating-point numbers."""
    assert fsum([0.1, 0.2]) == 0.3  # Using math.fsum for comparison
    assert Decimal(0.1) != Decimal("0.1")  # noqa: RUF032 deliberate float-construction trap


### Part B4; Design decision


def test_design_decision():
    """Test the design decision of using sun versus fsum in stats.mean."""
    xs = [0.1] * 10
    assert sum(xs) == 1.0  # Using sum for comparison
    assert fsum(xs) == 1.0  # Using math.fsum for comparison
