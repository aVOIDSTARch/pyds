# run_loader.py

## Imports
import logging
from pathlib import Path

from pyds.days.day13_exceptions.loader import load_readings
from pyds.utils.exceptions import HeaderError, LoaderError

## Data
DATA_DIR: Path = Path(__file__).parent / "data"
INPUT_FILENAME: str = "readings.csv"
INVALID_OUTPUT_FILENAME: str = "quarantine.csv"
src: Path = (DATA_DIR / INPUT_FILENAME)
out: Path = (DATA_DIR / INVALID_OUTPUT_FILENAME)

## Functions

### Load Data
def main() -> None:
  try:
    _, counts = load_readings(src, out)
  except(HeaderError) as err:
    print(err)
  except(LoaderError) as err:
    print(err)

  else:
    print(counts)

if __name__ == "__main__":
  logging.basicConfig(level=logging.WARNING)
  main()
