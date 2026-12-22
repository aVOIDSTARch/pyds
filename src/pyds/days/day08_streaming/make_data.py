# make_data.py

""" Day 8 Streaming

    File to generate a data file in csv format"""

## Imports
from pathlib import Path
from random import Random

## Global Variables
DATA_DIR: Path = Path(__file__).parent / "data"
FILENAME: str = "rides.csv"

## Main Function
def main() -> None:
  path: Path = (DATA_DIR / FILENAME)
  rng: Random = Random(8)
  with open(path, "w", encoding="utf-8") as f:
    f.write(f'{"ride_id"},{"fare_usd":<10}\n')
    f.writelines([f'{ride_id},{rng.lognormvariate(2.7, 0.6):.2f}\n' for ride_id in range(1, 5000001)])

if __name__ == "__main__":
  main()
