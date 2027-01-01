# test_loading.py

""" Test sensor data loading module """

## Imports
from datetime import datetime

import pytest

from pyds.days.day13_exceptions.loader import Reading, parse_number, parse_row
from pyds.utils.exceptions import RowError

## Test Data
good_date: datetime = datetime.fromisoformat('2026-12-01T00:00')

## Test Functions

### Test parse number
def test_parse_number():
  assert parse_number(3.14, 'temperature_c', -50, 60) == 3.14
  with pytest.raises(RowError):
    parse_number('', 'temperature_c', -50, 60)
    parse_number('N/A', 'temperature_c', -50, 60)
    parse_number('100', 'temperature_c', -50, 60)
    parse_number('-3.5', 'temperature_c', -50, 60)
    parse_number('nan', 'temperature_c', -50, 60)
    parse_number('inf', 'temperature_c', -50, 60)
    parse_number('', 'humidity_pct', 0, 100)
    parse_number('140', 'humidity_pct', 0, 100)
    parse_number('-10', 'humidity_pct', 0, 100)

### Test parse row
def test_parse_row():
  assert parse_row(['S01', '2026-12-01T00:00', '40', '90']) == Reading('S01', good_date, 40, 90)
  with pytest.raises(RowError):
    parse_row(['S01', '2026-12-32T00:00', '40', '90'])
    parse_row(['2026-12-01T00:00', '40', '90'])
    parse_row(['S01', '2026-12-01T00:00', '40', '90', 'test_field'])
    parse_row(['S01', '2026-12-01T00:00', '140', '90'])
    parse_row(['S01', '2026-12-01T00:00', '40', '190'])
