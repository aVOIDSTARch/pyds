# src/pyds/days/day13_exceptions/loader.py

""" Sensor File Loader module """

# Imports
import logging
from collections import NamedTuple, Counter
from datetime import datetime
from pathlib import Path
from pyds.utils.exceptions import LoaderError, RowError, HeaderError

## Logger Initialize
logger = logging.getLogger(__name__)

## Module Data

### NamedTuple for the column labels
class Reading(NamedTuple):
    sensor_id: str
    timestamp: datetime
    temperature_c: float
    humidity_pct: float

## Module Functions

### Parse a Number from a string in the file
def parse_number(text: str, name: str, low: float, high: float) -> float:
  pass

### Parse a row in the file for proper values
#### Raises RowError
def parse_row(fields: list[str]) -> Reading:
  pass

### Load and process data from a file
#### Raises LoaderError
#### Raises HeaderError
def load_readings(src: Path, quarantine: Path) -> tuple[list[Reading], Counter[str]]: ...
