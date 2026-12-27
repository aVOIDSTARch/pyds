# test_convert.py

""" Test library for the convert.py module """

## Imports
import json
from pathlib import Path

from pyds.days.day10_files.convert import (
  EXPECTED_RESULTS,
  INVALID,
  SRC,
  VALID,
  convert,
  validate_record,
)

## Test Data
line_one: dict[str, object] = {"ride_id": 100001,
                               "started_at": "2026-08-27T08:41:00",
                               "city": "Cambridge",
                               "distance_km": 2.71,
                               "fare": -4.5,
                               "payment": "card",
                               "rating": 4}
line_two: dict[str, object] = {"ride_id": 100002,
                               "started_at": "2026-08-27T08:41:00",
                               "city": "Washington, D.C.",
                               "distance_km": 2.71,
                               "fare": 7.38,
                               "payment": "card",
                               "rating": 4}
line_three: dict[str, object] = {"ride_id": -100003,
                               "started_at": "2026-08-27T08:41:00",
                               "city": "Cambridge",
                               "distance_km": 2.71,
                               "fare": 7.38,
                               "payment": "card",
                               "rating": 4}
line_four: dict[str, object] = {"ride_id": 100004,
                               "started_at": "2026-02-30T08:41:00",
                               "city": "Cambridge",
                               "distance_km": 2.71,
                               "fare": 7.38,
                               "payment": "card",
                               "rating": 4}
line_five: dict[str, object] = {"ride_id": 100005,
                               "started_at": "2026-08-27T08:41:00",
                               "city": "Cambridge",
                               "distance_km": 2.71,
                               "fare": 7.38,
                               "payment": "crypto",
                               "rating": 4}
line_six: dict[str, object] = {"ride_id": 100006,
                               "started_at": "2026-08-27T08:41:00",
                               "city": "Cambridge",
                               "distance_km": 2.71,
                               "fare": 7.38,
                               "payment": "card",
                               "rating": True}

EXPECTED_TEST_RESULTS: dict[str, int] = {
  "bad_enum": 1,
  "bad_timestamp": 1,
  "blank_line": 1,
  "bool_as_number": 1,
  "duplicate_id": 0,
  "malformed_json": 0,
  "missing_field": 0,
  "non_finite": 0,
  "not_a_record": 0,
  "not_an_object": 0,
  "out_of_range": 1,
  "unknown_field": 0,
  "valid": 1,
  "wrong_type": 0,
  "total_rejects_expected": 0,
  "total_records": 0,
}

TEST_RESULTS: dict[str, int] = {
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

## Test Functions

### Test Validation separate from convert
def test_validate_record() -> None:
  assert validate_record(line_one, TEST_RESULTS) == ["The fare is not a positive number: -4.5"]
  assert validate_record(line_two, TEST_RESULTS) == []
  assert validate_record(line_three, TEST_RESULTS) == ["This line has an invalid ride_id -100003"]
  assert validate_record(line_four, TEST_RESULTS) == ["This is not a valid datetime: 2026-02-30T08:41:00"]
  assert validate_record(line_five, TEST_RESULTS) == ["The payment type is not a valid type: crypto"]
  assert validate_record(line_six, TEST_RESULTS) == ["This rating value is stored as a boolean value: True"]
  assert TEST_RESULTS == EXPECTED_TEST_RESULTS

### Test Conversion with test data once validation passes test
def test_convert(tmp_path: Path) -> None:

  src = tmp_path / "in.txt"
  valid_dest = tmp_path / "valid.csv"
  reject_dest = tmp_path / "rejects.txt"

  rows = [json.dumps(line_one), "", json.dumps(line_two)]
  src.write_text("\n".join(rows) + "\n", encoding="utf-8")

  results_convert: dict[str, int] = convert(src, valid_dest, reject_dest)

  assert results_convert == TEST_RESULTS

def test_convert_full() -> None:
  results_full: dict[str, int] = convert(SRC, VALID, INVALID)

  assert results_full == EXPECTED_RESULTS
