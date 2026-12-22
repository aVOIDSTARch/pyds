# test_streaming.py

""" Tests for the streaming library """

## Imports
from collections.abc import Generator
from pathlib import Path

import pytest

from pyds.days.day08_streaming.streaming import FaresFile, running_stats
from pyds.math.stats import mean, variance

## Test Data
file_floats: list[float] = []
test_floats_1: list[float] = [10.0, 20.0, 30.0]
test_floats_2: list[float] = [10.0, 20.0, 30.0, 10.0, 25.0, 35.0]
test_floats_3: list[float] = [10.0, 20.0, 30.0, 40.0, 50.0]
test_one_float: list[float] = [5.0]
test_stability: list[float] = [1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16]
generator_1: Generator =  ((float) for float in test_floats_1)

## test the running_stats function
def test_running_stats():
  DATA_DIR: Path = Path(__file__).parent / "../src/pyds/days/day08_streaming/data"
  FILENAME: str = "rides.csv"
  path: Path = (DATA_DIR / FILENAME)
  file: FaresFile = FaresFile(path)

  with open(path, encoding="utf-8") as f:
        next(f)              # skip the header line
        for line in f:       # one line at a time
          file_floats.append(float(line.split(",")[1]))

  output_running_stats: dict[str, float] = running_stats(file)

  # test means
  assert output_running_stats["mean"] == pytest.approx(mean(file_floats))
  assert running_stats(test_floats_1)["mean"] == pytest.approx(mean(test_floats_1))
  assert running_stats(test_floats_2)["mean"] == pytest.approx(mean(test_floats_2))
  assert running_stats(test_floats_3)["mean"] == pytest.approx(mean(test_floats_3))
  assert running_stats(test_floats_1) == running_stats(float for float in test_floats_1)
  with pytest.raises(ValueError):
    running_stats(test_one_float)
  running_stats(generator_1)
  with pytest.raises(ValueError):
    running_stats(generator_1)

  # test variance
  assert output_running_stats["variance"] == pytest.approx(variance(file_floats))
  assert running_stats(test_floats_1)["variance"] == pytest.approx(variance(test_floats_1))
  assert running_stats(test_floats_2)["variance"] == pytest.approx(variance(test_floats_2))
  assert running_stats(test_floats_3)["variance"] == pytest.approx(variance(test_floats_3))
  assert running_stats(test_stability)["variance"] == pytest.approx(30.0)

  # test min and max
  assert output_running_stats["min"] == pytest.approx(min(file_floats))
  assert running_stats(test_floats_1)["min"] == pytest.approx(min(test_floats_1))
  assert running_stats(test_floats_2)["min"] == pytest.approx(min(test_floats_2))
  assert running_stats(test_floats_3)["min"] == pytest.approx(min(test_floats_3))

  assert output_running_stats["max"] == pytest.approx(max(file_floats))
  assert running_stats(test_floats_1)["max"] == pytest.approx(max(test_floats_1))
  assert running_stats(test_floats_2)["max"] == pytest.approx(max(test_floats_2))
  assert running_stats(test_floats_3)["max"] == pytest.approx(max(test_floats_3))
