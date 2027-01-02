# src/pyds/days/day13_exceptions/loader.py

""" Sensor File Loader module """

# Imports
import csv
import logging
from collections import Counter
from datetime import datetime
from math import inf, isnan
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

### Header
headers: list[str] = [
  "sensor_id",
  "timestamp",
  "temperature_c",
  "humidity_pct"
  ]

## Module Functions

### Parse a Number from a string in the file
#### Raises RowError
def parse_number(text: str, name: str, low: float, high: float) -> float:
    try:
      value: float = float(text)
    except(ValueError) as err:
      raise RowError("%s: not a number: %s", name, text) from err
    else:
      if value != inf:
        if isnan(value):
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

  if len(fields) == 4:
    try:
      return Reading(fields[0],
                    datetime.fromisoformat(fields[1]),
                    parse_number(fields[2], 'temperature_c', -50, 60),
                    parse_number(fields[3], 'humidity_pct', 0, 100))
    except(ValueError) as err:
      raise RowError(("Datetime has incorrect value: %s", fields[1])) from err
  else:
    raise RowError("Either too many or too few fields in row")

### Load and process data from a file
#### Raises LoaderError
#### Raises HeaderError
def load_readings(src: Path, quarantine: Path) -> tuple[list[Reading], Counter[str]]:
  header: list[str] = []
  readings_list: list[Reading] = []
  result_counter: Counter[str] = Counter({'loaded': 0, 'quarantined': 0, 'blank': 0})
  try:
    with (
      open(src, encoding="utf-8", newline="") as src_file,
      open(quarantine, 'w', encoding="utf-8",  newline="") as quarantine_file
      ):
        reader = csv.reader(src_file)
        writer = csv.writer(quarantine_file)
        try:
          header = next(reader) # the first row: a list[str]
        except(Exception) as err:
          logger.warning("%s", err)
          raise HeaderError("The header for this file is missing or malformed") from err
        else:
          if header == headers:
            # each later row: a list[str]
            for line_no, fields in enumerate(reader, start=2):
              try:
                if fields == []:
                  result_counter["blank"] += 1
                  continue
                reading: Reading = parse_row(fields)
              except(RowError) as err:
                result_counter["quarantined"] += 1
                logger.warning("line %d: %s", line_no, err)
                writer.writerow([('Bad row at %d: %s', line_no, fields), err])
              else:
                result_counter["loaded"] += 1
                readings_list.append(reading)
          else:
            error: str = 'Header does not contain the correct strings'
            logger.warning("%s", error)
            raise HeaderError('Header does not contain the correct strings')
  except(FileNotFoundError) as err:
    logger.warning("%s", err)
    raise LoaderError("The file failed to load") from err

  return (readings_list, result_counter)
