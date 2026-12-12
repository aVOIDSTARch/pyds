# stats.py

import math


# Find the mean of a list of numbers
def mean(xs: list[float]) -> float:
    """Compute the mean of a list of numbers."""
    if xs is None or len(xs) == 0:
        raise ValueError("Cannot compute mean of an empty list.")
    return math.fsum(xs) / len(xs)


# Find the median of a list of numbers
def median(xs: list[float]) -> float:
    """Compute the median of a list of numbers."""
    if xs is None or len(xs) == 0:
        raise ValueError("Cannot compute median of an empty list.")
    if len(xs) % 2 == 1:
        return sorted(xs)[len(xs) // 2]
    else:
        mid = len(xs) // 2
        return (sorted(xs)[mid - 1] + sorted(xs)[mid]) / 2


# Find the variance of a list of numbers
def variance(xs: list[float], *, ddof: int = 1) -> float:
    """Compute the variance of a list of numbers.

    Args:
        xs: A list of float values.
        ddof: Delta Degrees of Freedom. The divisor used in calculations is N - ddof, where N is the number of elements.

    Returns:
        The variance of the numbers in the list.
    """
    if xs is None or len(xs) == 0:
        raise ValueError("Cannot compute variance of an empty list.")
    if ddof < 0 or ddof >= len(xs):
        raise ValueError(
            "ddof must be non-negative and less than the number of elements in xs."
        )

    mean_value = mean(xs)
    return math.fsum((x - mean_value) ** 2 for x in xs) / (len(xs) - ddof)


# Compute the variance of a list of numbers.
def stdev(xs: list[float], *, ddof: int = 1) -> float:
    """compute the standard deviation of a list of numbers."""
    return math.sqrt(variance(xs, ddof=ddof))
