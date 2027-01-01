# src/pyds/days/day13_exceptions/loader.py

""" Sensor File Loader module """

# Imports
import csv
import logging
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from pyds.utils.exceptions import HeaderError, LoaderError, RowError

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
#### Raises RowError
def parse_number(text: str, name: str, low: float, high: float) -> float:
    try:
      value: float = float(text)
    except(ValueError) as err:
      raise RowError("%s: not a number: %s", name, text) from err
    else:
      if value.isfinite():
        if value.isnan():
          raise RowError("%s: nan: %s", name, text)
        elif value < low or value > high:
          raise RowError("%s: out of range: %s", name, text)
        else:
          return value
      else:
        raise RowError("%s: not finite: %s", name, text)


### Parse a row in the file for proper values
#### Raises RowError
def parse_row(fields: list[str]) -> Reading:
  row: Reading = Reading()
  if len(fields) == 4:
    Reading.sensor_id = fields[0]
    row.timestamp = datetime.fromisoformat(fields[1])
    row.temperature_c = parse_number(fields[2], 'temperature_c', -50, 60)
    row.humidity_pct = parse_number(fields[3], 'humidity_pct', 0, 100)
    return row
  else:
    raise RowError("Either too many or too few fields in row")

### Load and process data from a file
#### Raises LoaderError
#### Raises HeaderError
def load_readings(src: Path, quarantine: Path) -> tuple[list[Reading], Counter[str]]:
  header: str = ''
  readings_list: list[Reading] = []
  result_counter: Counter[str] = Counter({'loaded': 0, 'quarantined': 0, 'blank': 0})
  try:
    with (
      open(src, encoding="utf-8", newline="") as src_file,
      open(quarantine, encoding="utf-8", newline="") as quarantine_file
      ):
        reader = csv.reader(src_file)
        writer = csv.writer(quarantine_file)
        writer.writerow()
        try:
          result_counter["loaded"] += 1
          header = next(reader) # the first row: a list[str]
        except(Exception) as err:
          raise HeaderError("The header for this file is missing or malformed") from err
        else:
          # each later row: a list[str]
          for fields in reader:
            try:
              reading: Reading = parse_row(fields)
            except(RowError) as err:
              result_counter["quarantined"] += 1
              writer.writerow(('Bad row at %d: %s', err.lineno, fields), err)
            else:
              if fields == []:
                result_counter["blank"] += 1
              else:
                result_counter["loaded"] += 1
                readings_list.append(reading)
  except(FileNotFoundError) as err:
    raise LoaderError("The file failed to load") from err

  return (readings_list, result_counter)
