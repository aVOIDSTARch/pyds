# convert.py

""" Convert a messy JSON file to csv while preserving each flawed line with rationale """

## Imports
import csv
import json
from datetime import datetime
from enum import Enum
from math import isinf, isnan
from pathlib import Path

## Global Datasets

### List of used record ID numbers
USED_RECORD_NUMBERS: set[int] = set()

### Tuple containing the field names for a valid Ride Record
FIELDS = ("ride_id", "started_at", "city", "distance_km", "fare", "payment", "rating")

### Frozenset containing the accepted types of payment
PAYMENTS = frozenset({"card", "cash", "app"})

### Dictionary of Expected Values
EXPECTED_RESULTS: dict[str, int] = {
  "bad_enum": 80,
  "bad_timestamp": 94,
  "blank_line": 33,
  "bool_as_number": 99,
  "duplicate_id": 91,
  "malformed_json": 107,
  "missing_field": 94,
  "non_finite": 95,
  "not_a_record": 0,
  "not_an_object": 88,
  "out_of_range": 93,
  "unknown_field": 83,
  "valid": 18946,
  "wrong_type": 97,
  "total_rejects_expected": 1021,
  "total_records": 20000,
}

### Dictionary to accumulate results and compare the EXPECTED_RESULTS at end of run
accumulated_results: dict[str, int] = {
  "bad_enum": 0,
  "bad_timestamp": 0,
  "blank_line": 0,
  "bool_as_number": 0,
  "duplicate_id": 0,
  "malformed_json": 0,
  "missing_field": 0,
  "non_finite": 0,
  "not_a_record": 0,
  "not_an_object": 0,
  "out_of_range": 0,
  "unknown_field": 0,
  "valid": 0,
  "wrong_type": 0,
  "total_rejects_expected": 0,
  "total_records": 0,
}

### Dictionary of result cases and their associated strings of explanations
RESULTS_CASES: dict[str, str] = {
  "valid": "A complete, correct ride.",
  "whole_number_fare": "Fare is not a floating point number.",
  "no_rating": "No rating included.",
  "comma_in_city": "The city name contains a comma.",
  "not_an_object": "This record is not an object.",
  "missing_key": "Missing the key: ",
  "unknown_key": "This record contains an unknown key: ",
  "string_number": "Number was saved as a string: ",
  "bool_trap": "An integer value was saved as a Boolean value: ",
  "out_of_range": "The following values are out of range: ",
  "not_finite": "The value is not finite: ",
  "bad_enum": "Value not in enumerated range of values: ",
  "impossible_date": "This date is not possible: ",
}

### Enumerated class for the Payment Types accepted in the records
class PaymentTypes(Enum):
  CARD = "card"
  CASH = "cash"
  APP = "app"


## Directories and File Names
DATA_DIR: Path = Path(__file__).parent / "data"
INPUT_FILENAME: str = "rides.jsonl"
VALID_OUTPUT_FILENAME: str = "rides.csv"
INVALID_OUTPUT_FILENAME: str = "corrupted_records.txt"
SRC: Path = (DATA_DIR / INPUT_FILENAME)
VALID: Path = (DATA_DIR / VALID_OUTPUT_FILENAME)
INVALID: Path = (DATA_DIR / INVALID_OUTPUT_FILENAME)

## Validate a ride record
def validate_record(record: dict[str, object],
                    results_dict: dict[str, int] = accumulated_results
                    ) -> list[str]:
  errors: list[str] = []
  # Validate Fields
  for key in record:
    if key not in FIELDS:
      errors.append(f"Found unknown field of {key} in record")
      results_dict["unknown_field"] += 1
  # Check to make sure every field is present
  for field in FIELDS:
    if field not in record:
      errors.append(f"The field {field} is missing from this record.")
      results_dict["missing_field"] += 1

  ### Return before completing rest of checks if errors list contains errors at this point
  if len(errors) > 0:
    return errors

  ### Validate Ride IDs
  if record["ride_id"]:
    if isinstance(record["ride_id"], int):
      # Check for duplicate ID
      if record["ride_id"] in USED_RECORD_NUMBERS:
        errors.append(f"This record number has already appeared in the list - ride_id: {record["ride_id"]}")
        results_dict["duplicate_id"] += 1
      # Check payment type is valid
      if record["ride_id"] <= 0:
        errors.append(f"This line has an invalid ride_id {record['ride_id']}")
        results_dict["out_of_range"]
    # Check to see if the ride ID value one is represented as a boolean value
      if isinstance(record["ride_id"], bool):
        errors.append(f"This ride ID value is stored as a boolean value: {record["ride_id"]}")
        results_dict["bool_as_number"] += 1

  ### Validate payment field
  if record["payment"] not in PAYMENTS:
    errors.append(f"The payment type is not a valid type: {record["payment"]}")
    results_dict["bad_enum"] += 1

  ### Validate timestamp in started_at field
  if isinstance(record["started_at"], str):
    try:
      datetime.fromisoformat(record["started_at"])
    except ValueError:
      errors.append(f"This is not a valid datetime: {record["started_at"]}")
      results_dict["bad_timestamp"] += 1

  ### Validate Rating field
  # Check to see if the rating value one is represented as a boolean value
  if isinstance(record["rating"], bool):
    errors.append(f"This rating value is stored as a boolean value: {record["rating"]}")
    results_dict["bool_as_number"] += 1
  elif isinstance(record["rating"], int):
    if record["rating"] < 1 or record["rating"] > 5:
      errors.append(f"The record has an out-of-bounds rating value: {record['rating']}")
      results_dict["out_of_range"] += 1

  ### Validate Distance field
  # Check for finite distance, greater than 0, and value is not a string
  if isinstance(record["distance_km"], float):
    if record["distance_km"] <= 0:
      errors.append(f"The distance is not a positive number: {record['distance_km']}")
      results_dict["out_of_range"] += 1
    if isinf(record["distance_km"]) or isnan(record["distance_km"]):
      errors.append(f"Distance is not a finite number: {record['distance_km']}")
      results_dict["non_finite"] += 1
  if isinstance(record["distance_km"], str):
    errors.append(f"This distance is stored as a string object: {record['distance_km']}")
    results_dict["wrong_type"] += 1

  ### Validate Fare field
  # Check for finite fare and greater than 0
  if isinstance(record["fare"], float):
    if record["fare"] <= 0:
      errors.append(f"The fare is not a positive number: {record['fare']}")
      results_dict["out_of_range"] += 1
    if isinf(record["fare"]) or isnan(record["fare"]):
      errors.append(f"Fare is not a finite number: {record['fare']}")
      results_dict["non_finite"] += 1
  if isinstance(record["fare"], str):
    errors.append(f"This fare is stored as a string object: {record['fare']}")
    results_dict["wrong_type"] += 1

  ### Validate City Field
  # Verify the city is not an empty string or has a comma in the city name
  if record["city"] == "":
    errors.append(f"This record has no city value: {record['ride_id']}")
    results_dict["out_of_range"] += 1

  return errors

## Invalid Record String
def reject_record(file_line_num: int,
                                  error_list: list[str],
                                  raw_line: str) -> str:
  # remove new line in raw_line
  stripped: str = raw_line.rstrip("\n")
  return json.dumps({"line": file_line_num, "errors": error_list, "raw": stripped}, ensure_ascii=False) + '\n'

## Write record to file
def write_csv_record(record_writer: csv.DictWriter[str],
                     record: dict[str, object]) -> None:
  record_writer.writerow(record)

## Convert a JSON file to a set of Files - a CSV for valid ride records and a file of corrupted records
def convert(src: Path, valid: Path, invalid: Path) -> dict[str, int]:

## Open all three files in combined with statement
  with (
    open(src, encoding="utf-8") as src_file,
    open(valid, "w", encoding="utf-8", newline='') as valid_dest,
    open(invalid, "w", encoding="utf-8") as invalid_dest,
    ):
    ## csv writer object
    record_writer: csv.DictWriter[str] = csv.DictWriter(valid_dest,
                                 FIELDS,
                                 delimiter=',',
                                 quotechar='"',
                                 quoting=csv.QUOTE_MINIMAL)
    # Write header
    record_writer.writeheader()
    # parse file lines
    for line_no, line in enumerate(src_file, start=1):
      record: dict[str, object] = {}
      errors_list: list[str] = []
      try:
        # Check for blank_line
        if line.strip():
          # Load the JSON from line
          accumulated_results["total_records"] += 1
          extract = json.loads(line)
          # Ensure the JSON is a dict
          if isinstance(extract, dict):
            record = extract
            errors_list.extend(validate_record(record))
          else:
            errors_list.append(f"The data at line {accumulated_results["total_records"]} is not a record.")
            accumulated_results["not_an_object"] += 1
          # write final outputs for record
          if errors_list == []:
            if isinstance(record["ride_id"], int):
              USED_RECORD_NUMBERS.add(record["ride_id"])
            write_csv_record(record_writer, record)
            accumulated_results["valid"] += 1
          else:
            accumulated_results["total_rejects_expected"] += 1
            invalid_dest.write(reject_record(line_no, errors_list, line))
        else:
          accumulated_results["blank_line"] += 1
          accumulated_results["total_records"] += 1
      except json.JSONDecodeError as e:
        errors_list.append(f"This record is unreadable at line {e.lineno}")
        accumulated_results["malformed_json"] += 1
        accumulated_results["total_rejects_expected"] += 1
        invalid_dest.write(reject_record(line_no, errors_list, line))

  return accumulated_results
