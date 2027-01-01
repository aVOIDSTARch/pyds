# test_loading.py

""" Test sensor data loading module """

## Imports
from pytest import raises

from pyds.days.day13_exceptions.loader import parse_number

## Test Data

## Test Functions

### Test parse row
def test_parse_number():
  assert parse_number(3.14) == 3.14
  with raises:
    parse_number('')
