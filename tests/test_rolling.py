"""Test for Rolling Averages"""

from collections.abc import Sequence

from pyds.rolling import sma

test_data: list[float] = [11.0, 12.0, 13.0, 14.0, 15.0]


def naive_sma(input: Sequence[float], k: int) -> list[float]:
    slice: list[float] = []
    output: list[float] = []

    for i in range(len(input) - k + 1):
        slice = input[i : i + k]
        output.append(sum(slice) / k)

    return output

def test_rolling():
    assert(sma(test_data, 3) == naive_sma(test_data, 3))
