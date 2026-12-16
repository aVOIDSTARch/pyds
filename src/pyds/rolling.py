# Day 6

"""Rolling Averages

Simple Moving Average function"""

from collections.abc import Sequence


def sma(prices: Sequence[float], k: int) -> list[float]:
    """Simple moving average over every complete window of length k.

    Returns len(prices) - k + 1 values. Raises ValueError if k <= 0 or
    k > len(prices): a window longer than the series has no meaning.
    """
    if k <= 0:
        raise ValueError(f"k must be positive, got {k}")
    if k > len(prices):
        raise ValueError(f"k={k} is longer than the series ({len(prices)} prices)")

    total = sum(prices[:k])  # first window: summed ONCE
    output: list[float] = [total / k]  # empty-list-plus-first-value

    for i in range(1, len(prices) - k + 1):  # i = slide number
        total += prices[i + k - 1] - prices[i - 1]  # + entering, − leaving
        output.append(total / k)
    return output
