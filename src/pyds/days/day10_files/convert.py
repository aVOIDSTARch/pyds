# convert.py

""" Convert a messy JSON file to csv while preserving each flawed line with rationale """

## Imports
from enum import Enum
from pathlib import Path

## Global Datasets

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



## Open all three files in combined with statement
with (
    open((DATA_DIR / INPUT_FILENAME), encoding="utf-8") as src,
    open((DATA_DIR / VALID_OUTPUT_FILENAME), "a", encoding="utf-8") as valid_dest,
    open((DATA_DIR / INVALID_OUTPUT_FILENAME), "a", encoding="utf-8") as invalid_dest,
):
    for line in src:
        pass
