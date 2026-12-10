# stats.py testing

import pytest
from pyds.stats import mean

def test_mean():
  assert mean([1, 2, 3]) == 2
  assert mean([1, 2, 3]) == 3
