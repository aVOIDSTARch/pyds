# stats.py testing

from statistics import mean as std_mean
from statistics import median as std_median
from statistics import stdev as std_stdev
from statistics import variance as std_variance

import pytest

from pyds.math.stats import mean, median, stdev, variance

# Data for testing
CONTROL = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]
EVEN = [1, 3, 4, 7, 17, 25]
ODD = [1, 3, 4, 7, 17, 25, 34]
NEGATIVE = [1, -3, 4, 7, -17, -25]


def test_mean():
    assert mean(CONTROL) == pytest.approx(std_mean(CONTROL))
    assert mean(EVEN) == pytest.approx(std_mean(EVEN))
    assert mean(ODD) == pytest.approx(std_mean(ODD))
    assert mean(NEGATIVE) == pytest.approx(std_mean(NEGATIVE))
    assert mean([1, 2, 3]) == 2
    with pytest.raises(ValueError):
        mean([])


def test_median():
    assert median(CONTROL) == pytest.approx(std_median(CONTROL))
    assert median(EVEN) == pytest.approx(std_median(EVEN))
    assert median(ODD) == pytest.approx(std_median(ODD))
    assert median(NEGATIVE) == pytest.approx(std_median(NEGATIVE))
    assert median([1, 3, 2]) == 2
    assert median([1, 2, 3, 4]) == 2.5
    with pytest.raises(ValueError):
        median([])


def test_variance():
    assert variance(CONTROL) == pytest.approx(std_variance(CONTROL))
    assert variance(EVEN) == pytest.approx(std_variance(EVEN))
    assert variance(ODD) == pytest.approx(std_variance(ODD))
    assert variance(NEGATIVE) == pytest.approx(std_variance(NEGATIVE))
    assert variance([1, 2, 3]) == 1.0
    with pytest.raises(ValueError):
        variance([])
    with pytest.raises(ValueError):
        variance([1], ddof=1)


def test_stdev():
    assert stdev(CONTROL) == pytest.approx(std_stdev(CONTROL))
    assert stdev(EVEN) == pytest.approx(std_stdev(EVEN))
    assert stdev(ODD) == pytest.approx(std_stdev(ODD))
    assert stdev(NEGATIVE) == pytest.approx(std_stdev(NEGATIVE))
    assert stdev([1, 2, 3]) == 1.0
    with pytest.raises(ValueError):
        stdev([])
    with pytest.raises(ValueError):
        stdev([1], ddof=1)
